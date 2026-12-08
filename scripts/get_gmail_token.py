from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

flow = InstalledAppFlow.from_client_secrets_file(
    "credentials.json",
    SCOPES,
)
credentials = flow.run_local_server(
    port=0,
    access_type="offline",
    prompt="consent",
)

if not credentials.refresh_token:
    raise RuntimeError("Google did not return a refresh token")

Path("gmail_token.json").write_text(
    credentials.to_json(),
    encoding="utf-8",
)
print("Saved OAuth credentials to gmail_token.json")