"""
Verify Service Account Token
============================
Checks if we can load credentials and generate a Bearer token.
"""
import os
from google.oauth2 import service_account
import google.auth.transport.requests

SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
KEY_PATH = "credentials.json"

def get_token():
    if not os.path.exists(KEY_PATH):
        print(f"❌ Key file not found: {KEY_PATH}")
        return

    try:
        creds = service_account.Credentials.from_service_account_file(
            KEY_PATH, scopes=SCOPES
        )
        req = google.auth.transport.requests.Request()
        creds.refresh(req)
        
        print(f"✅ Token generated successfully!")
        print(f"Token length: {len(creds.token)}")
        print(f"Token starts with: {creds.token[:10]}...")
        
    except Exception as e:
        print(f"❌ Error generating token: {e}")

if __name__ == "__main__":
    get_token()
