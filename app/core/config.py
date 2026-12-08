import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    RESET_TOKEN_EXPIRE_MINUTES: int = 15
    GMAIL_OAUTH_CLIENT_ID: str = os.getenv("GMAIL_OAUTH_CLIENT_ID", "")
    GMAIL_OAUTH_CLIENT_SECRET: str = os.getenv("GMAIL_OAUTH_CLIENT_SECRET", "")
    GMAIL_OAUTH_REFRESH_TOKEN: str = os.getenv("GMAIL_OAUTH_REFRESH_TOKEN", "")
    GMAIL_SENDER_EMAIL: str = os.getenv("GMAIL_SENDER_EMAIL", "")
    EMAIL_FROM_NAME: str = "Aznaoure Art"
    ORDER_EMAILS: list[str] = [
        email.strip()
        for email in os.getenv("ORDER_EMAILS", "").split(",")
        if email.strip()
    ]
    ALLOWED_ORIGINS: str = os.getenv("ALLOWED_ORIGINS", "")
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "")
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    DAILY_SEMANTIC_SEARCH_LIMIT: int = 5

    @property
    def FRONTEND_URL(self) -> str:
        return self.ALLOWED_ORIGINS


settings = Settings()
