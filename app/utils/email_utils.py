from email.message import EmailMessage
from html import escape
import base64
from email.utils import formataddr

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.core.config import settings

GMAIL_SEND_SCOPE = "https://www.googleapis.com/auth/gmail.send"
GMAIL_TOKEN_URI = "https://oauth2.googleapis.com/token"

def _send_email(subject: str, to_emails: list[str], html: str) -> None:
    if not all(
        (
            settings.GMAIL_OAUTH_CLIENT_ID,
            settings.GMAIL_OAUTH_CLIENT_SECRET,
            settings.GMAIL_OAUTH_REFRESH_TOKEN,
            settings.GMAIL_SENDER_EMAIL,
        )
    ):
        raise RuntimeError(
            "GMAIL_OAUTH_CLIENT_ID, GMAIL_OAUTH_CLIENT_SECRET, "
            "GMAIL_OAUTH_REFRESH_TOKEN, and GMAIL_SENDER_EMAIL must be configured"
        )

    message = EmailMessage()
    message["From"] = formataddr((settings.EMAIL_FROM_NAME, settings.GMAIL_SENDER_EMAIL))
    message["To"] = ", ".join(to_emails)
    message["Subject"] = subject
    message.set_content("This email requires an HTML-capable mail client.")
    message.add_alternative(html, subtype="html")

    credentials = Credentials(
        token=None,
        refresh_token=settings.GMAIL_OAUTH_REFRESH_TOKEN,
        token_uri=GMAIL_TOKEN_URI,
        client_id=settings.GMAIL_OAUTH_CLIENT_ID,
        client_secret=settings.GMAIL_OAUTH_CLIENT_SECRET,
        scopes=[GMAIL_SEND_SCOPE],
    )
    credentials.refresh(Request())
    gmail = build("gmail", "v1", credentials=credentials, cache_discovery=False)
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    gmail.users().messages().send(
        userId="me",
        body={"raw": raw_message},
    ).execute()


def send_password_reset_email(to_email: str, reset_token: str) -> None:
    reset_link = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
    html = f"""
        <p>We received a request to reset your password.</p>
        <p><a href="{reset_link}">Click here to reset your password</a></p>
        <p>This link expires in {settings.RESET_TOKEN_EXPIRE_MINUTES} minutes.
        If you didn't request this, you can ignore this email.</p>
    """
    _send_email("Reset your Aznaoure Art password", [to_email], html)


def send_order_stakeholder_email(order) -> None:
    if not settings.ORDER_EMAILS:
        return

    items_html = "".join(
        f"<li>{escape(item.product_name)} x {item.quantity} "
        f"- {item.unit_price * item.quantity}</li>"
        for item in order.items
    )
    html = f"""
        <h2>New order #{order.id}</h2>
        <p>Customer: {escape(order.first_name)} {escape(order.last_name)}</p>
        <p>Email: {escape(order.email)}</p>
        <p>Phone: {escape(order.phone or "")}</p>
        <p>Shipping address: {escape(order.address)}, {escape(order.city)},
        {escape(order.zip_code)}, {escape(order.country)}</p>
        <ul>{items_html}</ul>
        <p>Subtotal: {order.subtotal}</p>
        <p>Shipping: {order.shipping_cost}</p>
        <p>Total: {order.total_amount}</p>
    """
    _send_email(f"New order #{order.id}", settings.ORDER_EMAILS, html)


def send_order_confirmation_email(to_email: str, order) -> None:
    items_html = "".join(
        f"<li>{escape(item.product_name)} x {item.quantity} "
        f"- {item.unit_price * item.quantity}</li>"
        for item in order.items
    )

    html = f"""
        <h2>Thank you for your order!</h2>
        <p>Hi {escape(order.first_name)},</p>
        <p>We've successfully received your order
        <strong>#{order.id}</strong>.</p>

        <h3>Order summary</h3>
        <ul>{items_html}</ul>

        <p>Subtotal: {order.subtotal}</p>
        <p>Shipping: {order.shipping_cost}</p>
        <p><strong>Total: {order.total_amount}</strong></p>

        <p>Your order will be delivered within 3 days.</p>
        <p>We'll contact you if we need any additional information.</p>
        <p>Thank you for choosing Aznaoure Art!</p>
    """

    _send_email(f"Order confirmation #{order.id} - Aznaoure Art", [to_email], html)
    