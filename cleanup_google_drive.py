#!/usr/bin/env python3
"""
Clean up Google Drive storage to free quota

Deletes all files from the service account's Google Drive
"""

import sys
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

def cleanup_google_drive(credentials_path='google_credentials.json'):
    """Delete all files from Google Drive"""

    print("Authenticating with Google Drive...")
    SCOPES = ['https://www.googleapis.com/auth/drive']
    credentials = Credentials.from_service_account_file(credentials_path, scopes=SCOPES)
    service = build('drive', 'v3', credentials=credentials)

    print("Fetching all files...")
    deleted = 0
    errors = 0

    page_token = None
    while True:
        try:
            response = service.files().list(
                pageSize=100,
                fields="nextPageToken, files(id, name)",
                pageToken=page_token
            ).execute()

            files = response.get('files', [])

            if not files:
                print("No files found.")
                break

            print(f"\nFound {len(files)} files. Deleting...")

            for file in files:
                try:
                    service.files().delete(fileId=file['id']).execute()
                    deleted += 1
                    if deleted % 10 == 0:
                        print(f"Deleted {deleted} files...")
                except Exception as e:
                    errors += 1
                    print(f"Error deleting {file.get('name', 'unknown')}: {e}")

            page_token = response.get('nextPageToken', None)
            if page_token is None:
                break

        except Exception as e:
            print(f"Error fetching files: {e}")
            break

    print(f"\n{'='*60}")
    print(f"Cleanup Complete")
    print(f"{'='*60}")
    print(f"Deleted: {deleted} files")
    print(f"Errors: {errors}")
    print(f"{'='*60}\n")

    return deleted

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Clean up Google Drive storage")
    parser.add_argument('--creds', default='google_credentials.json', help='Credentials file')
    args = parser.parse_args()

    deleted = cleanup_google_drive(args.creds)
    sys.exit(0 if deleted > 0 or deleted == 0 else 1)
