"""
Gmail Integration for Intoglo
Handles email reading (IMAP) and sending (SMTP) using app password authentication
"""

import imaplib
import smtplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
import os
from datetime import datetime
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/opt/intoglo/tanya/.env')

class GmailClient:
    def __init__(self):
        self.email = os.getenv('GMAIL_USER')
        self.password = os.getenv('GMAIL_APP_PASSWORD').replace(' ', '')  # Remove spaces from app password
        self.imap_server = 'imap.gmail.com'
        self.smtp_server = 'smtp.gmail.com'
        self.imap_port = 993
        self.smtp_port = 587

    def connect_imap(self) -> imaplib.IMAP4_SSL:
        """Establish IMAP connection to Gmail"""
        mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
        mail.login(self.email, self.password)
        return mail

    def get_folders(self) -> List[str]:
        """List all available email folders"""
        mail = self.connect_imap()
        status, folders = mail.list()
        mail.logout()

        folder_list = []
        for folder in folders:
            folder_list.append(folder.decode())
        return folder_list

    def search_emails(self,
                     folder: str = 'INBOX',
                     criteria: str = 'ALL',
                     limit: int = 10) -> List[Dict]:
        """
        Search and fetch emails from a folder

        Args:
            folder: Email folder (default: 'INBOX')
            criteria: IMAP search criteria (e.g., 'ALL', 'UNSEEN', 'FROM "sender@example.com"')
            limit: Maximum number of emails to fetch

        Returns:
            List of email dictionaries with subject, from, date, body
        """
        mail = self.connect_imap()
        mail.select(folder)

        status, messages = mail.search(None, criteria)
        email_ids = messages[0].split()

        # Get most recent emails (reverse order)
        email_ids = email_ids[-limit:][::-1]

        emails = []
        for email_id in email_ids:
            status, msg_data = mail.fetch(email_id, '(RFC822)')

            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])

                    # Decode subject
                    subject_header = msg['Subject']
                    if subject_header:
                        subject = decode_header(subject_header)[0][0]
                        if isinstance(subject, bytes):
                            subject = subject.decode(errors='replace')
                    else:
                        subject = '(No Subject)'

                    # Get email body
                    body = self._get_email_body(msg)

                    emails.append({
                        'id': email_id.decode(),
                        'subject': subject,
                        'from': msg['From'],
                        'to': msg['To'],
                        'cc': msg.get('Cc', ''),
                        'date': msg['Date'],
                        'body': body,
                        'has_attachments': self._has_attachments(msg)
                    })

        mail.logout()
        return emails

    def _get_email_body(self, msg) -> str:
        """Extract email body from message"""
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))

                if content_type == "text/plain" and "attachment" not in content_disposition:
                    try:
                        body = part.get_payload(decode=True).decode()
                        break
                    except:
                        pass
        else:
            try:
                body = msg.get_payload(decode=True).decode()
            except:
                pass

        return body

    def _has_attachments(self, msg) -> bool:
        """Check if email has attachments"""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_disposition() == 'attachment':
                    return True
        return False

    def send_email(self,
                   to: str,
                   subject: str,
                   body: str,
                   cc: Optional[str] = None,
                   bcc: Optional[str] = None) -> bool:
        """
        Send an email via Gmail SMTP

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            cc: CC recipients (comma-separated)
            bcc: BCC recipients (comma-separated)

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = to
            msg['Subject'] = subject

            if cc:
                msg['Cc'] = cc
            if bcc:
                msg['Bcc'] = bcc

            msg.attach(MIMEText(body, 'plain'))

            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)

            # Send email
            text = msg.as_string()
            server.sendmail(self.email, to, text)
            server.quit()

            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False

    def mark_as_read(self, email_id: str, folder: str = 'INBOX'):
        """Mark an email as read"""
        mail = self.connect_imap()
        mail.select(folder)
        mail.store(email_id, '+FLAGS', '\\Seen')
        mail.logout()

    def mark_as_unread(self, email_id: str, folder: str = 'INBOX'):
        """Mark an email as unread"""
        mail = self.connect_imap()
        mail.select(folder)
        mail.store(email_id, '-FLAGS', '\\Seen')
        mail.logout()


# Convenience functions
def get_recent_emails(count: int = 10, folder: str = 'INBOX') -> List[Dict]:
    """Get recent emails from inbox"""
    client = GmailClient()
    return client.search_emails(folder=folder, limit=count)


def get_unread_emails(count: int = 10, folder: str = 'INBOX') -> List[Dict]:
    """Get unread emails from inbox"""
    client = GmailClient()
    return client.search_emails(folder=folder, criteria='UNSEEN', limit=count)


def send_email(to: str, subject: str, body: str) -> bool:
    """Send an email"""
    client = GmailClient()
    return client.send_email(to, subject, body)


if __name__ == '__main__':
    # Test the connection
    print("Testing Gmail connection...")
    client = GmailClient()

    print("\n1. Fetching folders...")
    folders = client.get_folders()
    print(f"Found {len(folders)} folders")

    print("\n2. Fetching 5 most recent emails...")
    emails = client.search_emails(limit=5)
    print(f"Found {len(emails)} emails:")
    for i, email_data in enumerate(emails, 1):
        print(f"\n{i}. {email_data['subject']}")
        print(f"   From: {email_data['from']}")
        print(f"   Date: {email_data['date']}")
        print(f"   Preview: {email_data['body'][:100]}...")

    print("\n✓ Gmail integration working!")
