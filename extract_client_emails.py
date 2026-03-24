"""
Extract client email addresses from emails sent by Kiran or Yash
where ops@intoglo.com is CC'd

Filters:
- Only emails FROM kiran.bisht@intoglo.com OR yash.joshi@intoglo.com
- Only emails where ops@intoglo.com is in CC (strictly CC, not To or BCC)
- Excludes domains: intoglo.com, maersk.com, hlag.com
"""

import imaplib
import email
from email.header import decode_header
from email.utils import getaddresses, parsedate_to_datetime
import json
import csv
from datetime import datetime
from typing import List, Dict, Set
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/opt/intoglo/tanya/.env')

# Configuration
SENDERS = ['kiran.bisht@intoglo.com', 'yash.joshi@intoglo.com']
CC_REQUIRED = 'ops@intoglo.com'
EXCLUDED_DOMAINS = ['intoglo.com', 'maersk.com', 'hlag.com']

def connect_imap():
    """Connect to Gmail via IMAP"""
    email_user = os.getenv('GMAIL_USER')
    password = os.getenv('GMAIL_APP_PASSWORD').replace(' ', '')

    mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
    mail.login(email_user, password)
    return mail

def extract_email_addresses(header_value: str) -> List[str]:
    """Extract all email addresses from a header field"""
    if not header_value:
        return []

    # Use email.utils.getaddresses to properly parse email headers
    addresses = getaddresses([header_value])
    return [addr[1].lower() for addr in addresses if addr[1]]

def get_domain(email_addr: str) -> str:
    """Extract domain from email address"""
    return email_addr.split('@')[1] if '@' in email_addr else ''

def is_excluded_domain(email_addr: str) -> bool:
    """Check if email domain should be excluded"""
    domain = get_domain(email_addr)
    return domain in EXCLUDED_DOMAINS

def decode_subject(subject_header):
    """Decode email subject"""
    if not subject_header:
        return ""

    decoded = decode_header(subject_header)
    subject = ""
    for part, encoding in decoded:
        if isinstance(part, bytes):
            subject += part.decode(encoding or 'utf-8', errors='ignore')
        else:
            subject += str(part)
    return subject

def parse_email_date(date_str: str) -> str:
    """Parse email date to ISO format"""
    try:
        dt = parsedate_to_datetime(date_str)
        return dt.strftime('%Y-%m-%d')
    except:
        return date_str

def search_emails_with_cc():
    """Search Gmail and extract client email addresses"""

    print("Connecting to Gmail...")
    mail = connect_imap()
    mail.select('INBOX')

    all_results = []
    seen_emails = set()  # For deduplication

    # Search for emails from each sender
    for sender in SENDERS:
        print(f"\nSearching emails from {sender}...")

        # Search for emails from this sender
        status, messages = mail.search(None, f'FROM "{sender}"')
        email_ids = messages[0].split()

        print(f"Found {len(email_ids)} emails from {sender}")

        # Process emails (most recent first)
        for email_id in reversed(email_ids):
            try:
                # Fetch the email
                status, msg_data = mail.fetch(email_id, '(RFC822)')

                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        # Parse the email
                        msg = email.message_from_bytes(response_part[1])

                        # Extract headers
                        from_header = msg.get('From', '')
                        to_header = msg.get('To', '')
                        cc_header = msg.get('Cc', '')
                        subject = decode_subject(msg.get('Subject', ''))
                        date = msg.get('Date', '')

                        # Extract email addresses
                        to_addresses = extract_email_addresses(to_header)
                        cc_addresses = extract_email_addresses(cc_header)

                        # Check if ops@intoglo.com is in CC (strict check)
                        if CC_REQUIRED.lower() not in cc_addresses:
                            continue

                        # If ops@intoglo.com is also in To, skip (strict CC only)
                        if CC_REQUIRED.lower() in to_addresses:
                            continue

                        # Extract all recipient addresses (To + CC)
                        all_recipients = to_addresses + cc_addresses

                        # Filter and deduplicate
                        for recipient_email in all_recipients:
                            # Skip excluded domains
                            if is_excluded_domain(recipient_email):
                                continue

                            # Skip if already seen
                            if recipient_email in seen_emails:
                                continue

                            seen_emails.add(recipient_email)

                            # Add to results
                            all_results.append({
                                'email': recipient_email,
                                'domain': get_domain(recipient_email),
                                'sender': sender,
                                'subject': subject,
                                'date': parse_email_date(date)
                            })

            except Exception as e:
                print(f"Error processing email {email_id}: {e}")
                continue

    mail.logout()
    return all_results

def save_to_csv(data: List[Dict], filename: str):
    """Save results to CSV file"""
    if not data:
        print("No data to save")
        return

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['email', 'domain', 'sender', 'subject', 'date'])
        writer.writeheader()
        writer.writerows(data)

    print(f"\nSaved {len(data)} unique email addresses to {filename}")

def send_results(csv_file: str, count: int):
    """Send CSV file to tanya.raghav@intoglo.com"""
    print("\nSending results via email...")

    # Read CSV content
    with open(csv_file, 'r') as f:
        csv_content = f.read()

    # Compose email body
    body = f"""Client Email Addresses Extracted

Search Criteria:
- Emails from: {', '.join(SENDERS)}
- Where ops@intoglo.com is CC'd (strictly CC, not To)
- Excluded domains: {', '.join(EXCLUDED_DOMAINS)}

Total unique email addresses found: {count}

CSV file content:

{csv_content}

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

    # Use gmail_integration to send
    from gmail_integration import send_email

    success = send_email(
        to='tanya.raghav@intoglo.com',
        subject='Client Email Addresses - Extracted from Kiran & Yash Emails',
        body=body
    )

    if success:
        print("✓ Email sent successfully to tanya.raghav@intoglo.com")
    else:
        print("✗ Failed to send email")

if __name__ == '__main__':
    print("=" * 60)
    print("CLIENT EMAIL EXTRACTION")
    print("=" * 60)

    # Extract email addresses
    results = search_emails_with_cc()

    # Save to CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_filename = f'/opt/intoglo/tanya/client_emails_{timestamp}.csv'
    save_to_csv(results, csv_filename)

    # Save to JSON as well for reference
    json_filename = csv_filename.replace('.csv', '.json')
    with open(json_filename, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Also saved JSON version: {json_filename}")

    # Send results
    if results:
        send_results(csv_filename, len(results))
    else:
        print("\n⚠ No matching emails found. No email sent.")

    print("\n" + "=" * 60)
    print("COMPLETED")
    print("=" * 60)
