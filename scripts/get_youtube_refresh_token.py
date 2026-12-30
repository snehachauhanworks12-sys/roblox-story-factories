"""Obtain a YouTube upload refresh token using a local OAuth Desktop client."""

import argparse
import os
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sign in locally and print values to save as repository secrets."
    )
    parser.add_argument(
        "--client-secrets",
        type=Path,
        default=Path(os.environ.get("GOOGLE_CLIENT_SECRETS_FILE", "client_secret.json")),
        help="Untracked OAuth Desktop client JSON file.",
    )
    args = parser.parse_args()

    from google_auth_oauthlib.flow import InstalledAppFlow

    flow = InstalledAppFlow.from_client_secrets_file(
        str(args.client_secrets),
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    credentials = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not credentials.refresh_token:
        raise RuntimeError(
            "Google did not return a refresh token. Revoke this app's access and retry."
        )
    print("Save these values as GitHub Actions repository secrets; do not commit them:")
    print(f"YOUTUBE_CLIENT_ID={credentials.client_id}")
    print(f"YOUTUBE_CLIENT_SECRET={credentials.client_secret}")
    print(f"YOUTUBE_REFRESH_TOKEN={credentials.refresh_token}")


if __name__ == "__main__":
    main()
