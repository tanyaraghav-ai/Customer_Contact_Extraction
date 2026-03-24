"""
Gmail Email Contact Extractor (IMAP Version)
Extracts external email contacts from emails with specific filters

Filters:
- From: kiran.bisht@intoglo.com OR yash.joshi@intoglo.com
- CC: ops@intoglo.com (strictly CC only)
- Extracts: All To and CC recipients
- Excludes: intoglo.com, maersk.com, hlag.com domains

Usage:
    python extract_external_contacts.py
"""

import re
import csv
from email.utils import getaddresses
from gmail_integration import GmailClient
from datetime import datetime

# Domains to exclude from extraction
EXCLUDED_DOMAINS = ['intoglo.com', 'maersk.com', 'hlag.com', 'hapag-lloyd.com', 'cma-cgm.com']

# Senders to filter
TARGET_SENDERS = ['kiran.bisht@intoglo.com', 'yash.joshi@intoglo.com']


def parse_email_addresses(email_string):
    """Parse email addresses from header string"""
    if not email_string:
        return []

    # Use email.utils.getaddresses to properly parse email headers
    parsed = getaddresses([email_string])
    return [email.lower() for name, email in parsed if email]


def extract_domain(email):
    """Extract domain from email address"""
    if '@' in email:
        return email.split('@')[1].lower()
    return ''


def is_excluded_domain(email):
    """Check if email domain should be excluded"""
    domain = extract_domain(email)
    return any(excluded in domain for excluded in EXCLUDED_DOMAINS)


def check_cc_contains_ops(cc_field):
    """Check if ops@intoglo.com is in CC field"""
    if not cc_field:
        return False

    cc_emails = parse_email_addresses(cc_field)
    return 'ops@intoglo.com' in cc_emails


def extract_external_contacts(max_emails=500):
    """Extract external contacts from filtered emails"""

    client = GmailClient()

    print("Gmail Email Contact Extractor")
    print("=" * 80)
    print(f"Searching for emails from: {', '.join(TARGET_SENDERS)}")
    print(f"That CC: ops@intoglo.com")
    print(f"Excluding domains: {', '.join(EXCLUDED_DOMAINS)}\n")

    # Get all emails (we'll filter programmatically)
    print(f"Fetching up to {max_emails} emails...")
    all_emails = client.search_emails(criteria='ALL', limit=max_emails)

    print(f"Retrieved {len(all_emails)} total emails")
    print("Filtering by sender and CC criteria...\n")

    # Filter emails
    matching_emails = []
    external_contacts = {}  # email -> details

    for email in all_emails:
        # Check if from target senders
        from_email = email.get('from', '').lower()
        if not any(sender in from_email for sender in TARGET_SENDERS):
            continue

        # Check if ops@intoglo.com is in CC (strict)
        cc_field = email.get('cc', '')
        to_field = email.get('to', '')

        # Skip if no CC field
        if not cc_field:
            continue

        # Check if ops@intoglo.com is specifically in CC
        if not check_cc_contains_ops(cc_field):
            continue

        # Skip if ops@intoglo.com is in To field (CC only requirement)
        to_emails = parse_email_addresses(to_field)
        if 'ops@intoglo.com' in to_emails:
            continue

        # This email matches our criteria
        matching_emails.append(email)

        # Extract all To and CC recipients
        all_recipients = []
        all_recipients.extend(parse_email_addresses(to_field))
        all_recipients.extend(parse_email_addresses(cc_field))

        # Filter out excluded domains and collect unique contacts
        for recipient in all_recipients:
            if recipient and not is_excluded_domain(recipient):
                if recipient not in external_contacts:
                    external_contacts[recipient] = {
                        'email': recipient,
                        'domain': extract_domain(recipient),
                        'first_seen_sender': from_email,
                        'first_seen_subject': email.get('subject', 'N/A'),
                        'first_seen_date': email.get('date', 'N/A'),
                        'count': 1
                    }
                else:
                    external_contacts[recipient]['count'] += 1

    print(f"Found {len(matching_emails)} emails matching criteria")
    print(f"Extracted {len(external_contacts)} unique external contacts\n")

    return list(external_contacts.values()), matching_emails


def save_to_csv(contacts, filename='external_contacts.csv'):
    """Save extracted contacts to CSV"""
    if not contacts:
        print("No contacts to save")
        return

    with open(filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['email', 'domain', 'count', 'first_seen_sender', 'first_seen_subject', 'first_seen_date']
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(contacts)

    print(f"✓ Contacts saved to: {filename}")


def main():
    """Main extraction function"""

    # Extract contacts
    contacts, matching_emails = extract_external_contacts(max_emails=500)

    if contacts:
        # Sort by frequency
        contacts_sorted = sorted(contacts, key=lambda x: x['count'], reverse=True)

        # Display summary
        print("\n" + "=" * 80)
        print("EXTRACTION SUMMARY")
        print("=" * 80)
        print(f"Total matching emails: {len(matching_emails)}")
        print(f"Unique external contacts: {len(contacts_sorted)}")
        print("\nTop 10 Most Frequent Contacts:")
        print("-" * 80)

        for i, contact in enumerate(contacts_sorted[:10], 1):
            print(f"{i}. {contact['email']} ({contact['domain']})")
            print(f"   Count: {contact['count']} | First seen: {contact['first_seen_date']}")

        # Save to CSV
        print("\n" + "=" * 80)
        save_to_csv(contacts_sorted)

        # Send email with results
        from gmail_integration import send_email

        print("\nSending results to tanya.raghav@intoglo.com...")

        email_body = f"""Hi Tanya,

Email contact extraction complete!

Summary:
- Matching emails found: {len(matching_emails)}
- Unique external contacts: {len(contacts_sorted)}
- CSV file: external_contacts.csv

Filters applied:
- From: kiran.bisht@intoglo.com OR yash.joshi@intoglo.com
- CC: ops@intoglo.com (strict)
- Excluded domains: {', '.join(EXCLUDED_DOMAINS)}

Top 5 contacts by frequency:
{chr(10).join([f"{i}. {c['email']} ({c['count']} emails)" for i, c in enumerate(contacts_sorted[:5], 1)])}

Full results are in the attached CSV file.

Best regards,
Claude Code
"""

        result = send_email(
            to='tanya.raghav@intoglo.com',
            subject=f'External Email Contacts Extracted - {len(contacts_sorted)} contacts found',
            body=email_body
        )

        if result:
            print("✓ Email sent successfully!")
        else:
            print("✗ Failed to send email")
    else:
        print("\nNo external contacts found matching the criteria.")


if __name__ == '__main__':
    main()
