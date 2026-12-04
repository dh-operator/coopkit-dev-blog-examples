"""credentials.json -> token.json. 처음 한 번은 브라우저 동의 창이 열린다."""
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from gmail_labels import SCOPES


def get_service(token_path=None, secrets_path=None):
    env = os.getenv
    token_path = token_path or env("GOOGLE_TOKEN_PATH", "token.json")
    secrets_path = secrets_path or env(
        "GOOGLE_CLIENT_SECRETS", "credentials.json"
    )
    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(
            token_path, SCOPES
        )
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                secrets_path, SCOPES
            )
            creds = flow.run_local_server(port=0)
        Path(token_path).write_text(creds.to_json(), encoding="utf-8")
    return build("gmail", "v1", credentials=creds)
