"""
Gmail Email ID Extractor
Extracts email IDs from Gmail with specific sender and CC filters

Filters:
- From: kiran.bisht@intoglo.com OR yash.joshi@intoglo.com
- CC: ops@intoglo.com

Usage:
    python gmail_email_extractor.py

Requirements:
    pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
"""

import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Gmail API scope for readonly access
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


def authenticate_gmail():
    """Authenticate and return Gmail API service."""
    creds = None
    token_path = 'token.pickle'
    credentials_path = 'credentials.json'

    # Token file stores the user's access and refresh tokens
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"Missing {credentials_path}. Download it from Google Cloud Console:\n"
                    "1. Go to https://console.cloud.google.com/apis/credentials\n"
                    "2. Create OAuth 2.0 Client ID (Desktop app)\n"
                    "3. Download and save as credentials.json"
                )
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    return build('gmail', 'v1', credentials=creds)


def extract_emails(service, max_results=100):
    """
    Extract email IDs matching the filters.

    Args:
        service: Gmail API service instance
        max_results: Maximum number of emails to retrieve

    Returns:
        List of dictionaries containing email details
    """
    # Gmail search query
    # (from:kiran.bisht@intoglo.com OR from:yash.joshi@intoglo.com) AND cc:ops@intoglo.com
    query = "(from:kiran.bisht@intoglo.com OR from:yash.joshi@intoglo.com) cc:ops@intoglo.com"

    print(f"Searching with query: {query}\n")

    try:
        # Call the Gmail API to search messages
        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()

        messages = results.get('messages', [])

        if not messages:
            print("No emails found matching the criteria.")
            return []

        print(f"Found {len(messages)} emails\n")

        email_data = []

        for msg in messages:
            # Get full message details
            message = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='metadata',
                metadataHeaders=['From', 'To', 'Cc', 'Subject', 'Date']
            ).execute()

            headers = message['payload']['headers']

            # Extract header values
            email_info = {
                'id': msg['id'],
                'threadId': message['threadId']
            }

            for header in headers:
                name = header['name']
                if name in ['From', 'To', 'Cc', 'Subject', 'Date']:
                    email_info[name] = header['value']

            email_data.append(email_info)

        return email_data

    except Exception as e:
        print(f"Error retrieving emails: {e}")
        return []


def main():
    """Main function to extract and display emails."""
    print("Gmail Email Extractor")
    print("=" * 60)

    # Authenticate
    print("Authenticating with Gmail...")
    service = authenticate_gmail()
    print("Authentication successful!\n")

    # Extract emails
    emails = extract_emails(service)

    if emails:
        print("\nExtracted Emails:")
        print("=" * 60)

        for i, email in enumerate(emails, 1):
            print(f"\n{i}. Email ID: {email['id']}")
            print(f"   Thread ID: {email.get('threadId', 'N/A')}")
            print(f"   From: {email.get('From', 'N/A')}")
            print(f"   To: {email.get('To', 'N/A')}")
            print(f"   Cc: {email.get('Cc', 'N/A')}")
            print(f"   Subject: {email.get('Subject', 'N/A')}")
            print(f"   Date: {email.get('Date', 'N/A')}")

        # Save to CSV
        import csv
        output_file = 'extracted_emails.csv'

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            if emails:
                writer = csv.DictWriter(f, fieldnames=emails[0].keys())
                writer.writeheader()
                writer.writerows(emails)

        print(f"\n\nEmails saved to: {output_file}")
        print(f"Total emails extracted: {len(emails)}")


if __name__ == '__main__':
    main()
