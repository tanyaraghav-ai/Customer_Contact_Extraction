"""
Gmail External Contact Extractor - ALL Contacts (No ops@ filter)
Date Range: September 1, 2025 - November 30, 2025

Extracts ALL external contacts from emails, no ops@ requirement
"""

import csv
from email.utils import getaddresses
from gmail_integration import GmailClient
from collections import defaultdict

TARGET_SENDERS = ['vinita@intoglo.com', 'nitish.dua@intoglo.com', 'tanya.raghav@intoglo.com']
EXCLUDED_DOMAINS = ['intoglo.com', 'maersk.com', 'hlag.com', 'hapag-lloyd.com', 'cma-cgm.com']
START_DATE = '01-Sep-2025'
END_DATE = '30-Nov-2025'


def parse_email_addresses(email_string):
    if not email_string:
        return []
    parsed = getaddresses([email_string])
    return [email.lower().strip() for name, email in parsed if email]


def extract_domain(email):
    if '@' in email:
        return email.split('@')[1].lower()
    return ''


def is_excluded_domain(email):
    domain = extract_domain(email)
    return any(excluded in domain for excluded in EXCLUDED_DOMAINS)


def extract_sender_email(from_field):
    if not from_field:
        return ''
    emails = parse_email_addresses(from_field)
    return emails[0] if emails else from_field.lower()


def main():
    client = GmailClient()

    print("Gmail External Contact Extractor - ALL CONTACTS")
    print("=" * 80)
    print(f"DATE RANGE: {START_DATE} to {END_DATE}")
    print(f"From: {', '.join(TARGET_SENDERS)}")
    print(f"Filter: NONE - extracting all external contacts")
    print(f"Excluded: {', '.join(EXCLUDED_DOMAINS)}\n")

    all_emails = []
    for sender in TARGET_SENDERS:
        print(f"Fetching emails from {sender}...")
        search_criteria = f'FROM "{sender}" SINCE {START_DATE} BEFORE 01-Dec-2025'
        emails = client.search_emails(criteria=search_criteria, limit=500)
        print(f"  Found {len(emails)} emails")
        all_emails.extend(emails)

    print(f"\nTotal emails: {len(all_emails)}")
    print("Extracting all external contacts...\n")

    contact_records = []

    for email in all_emails:
        cc_field = email.get('cc') or ''
        to_field = email.get('to') or ''

        # Extract all recipients
        all_recipients = []
        all_recipients.extend(parse_email_addresses(to_field))
        all_recipients.extend(parse_email_addresses(cc_field))

        sender_email = extract_sender_email(email.get('from', ''))

        for recipient in all_recipients:
            if recipient and not is_excluded_domain(recipient):
                contact_records.append({
                    'email': recipient,
                    'domain': extract_domain(recipient),
                    'sender': sender_email,
                    'subject': email.get('subject', 'N/A')[:100],
                    'date': email.get('date', 'N/A')
                })

    print(f"✓ {len(contact_records)} contact records extracted\n")

    # Deduplicate
    unique_contacts = {}
    for record in contact_records:
        email_addr = record['email']
        if email_addr not in unique_contacts:
            unique_contacts[email_addr] = record.copy()
            unique_contacts[email_addr]['count'] = 1
        else:
            unique_contacts[email_addr]['count'] += 1

    contacts_sorted = sorted(unique_contacts.values(), key=lambda x: x['count'], reverse=True)

    print("=" * 80)
    print(f"RESULTS (Sep - Nov 2025) - ALL EXTERNAL CONTACTS")
    print("=" * 80)
    print(f"Total emails processed: {len(all_emails)}")
    print(f"Unique external contacts: {len(contacts_sorted)}\n")

    if contacts_sorted:
        # Group by domain
        domains = defaultdict(int)
        for contact in contacts_sorted:
            domains[contact['domain']] += contact['count']

        print("Top 10 Domains:")
        print("-" * 80)
        for i, (domain, count) in enumerate(sorted(domains.items(), key=lambda x: x[1], reverse=True)[:10], 1):
            contact_count = len([c for c in contacts_sorted if c['domain'] == domain])
            print(f"{i}. {domain} - {count} emails ({contact_count} contacts)")

        print(f"\nTop 30 Contacts:")
        print("-" * 80)
        for i, contact in enumerate(contacts_sorted[:30], 1):
            print(f"{i}. {contact['email']:50} {contact['count']:3} emails")

        # Save CSV
        filename = 'all_external_contacts_sep_nov2025.csv'
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['email', 'domain', 'count', 'sender', 'subject', 'date']
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(contacts_sorted)

        print(f"\n✓ Saved to: {filename}")

        # Send email
        from gmail_integration import send_email

        top_domains_text = '\\n'.join([f"{i}. {d} - {c} emails" for i, (d, c) in enumerate(sorted(domains.items(), key=lambda x: x[1], reverse=True)[:10], 1)])
        top_contacts_text = '\\n'.join([f"{i}. {c['email']} - {c['count']} emails" for i, c in enumerate(contacts_sorted[:20], 1)])

        email_body = f"""Hi Tanya,

External contact extraction complete for September - November 2025!

SEARCH CRITERIA:
• From: vinita@intoglo.com, nitish.dua@intoglo.com, tanya.raghav@intoglo.com
• Date: Sep 1, 2025 - Nov 30, 2025
• Filter: NONE - all external contacts extracted
• Excluded: {', '.join(EXCLUDED_DOMAINS)}

SUMMARY:
• Total emails processed: {len(all_emails)}
• Total contact records: {len(contact_records)}
• Unique external contacts: {len(contacts_sorted)}

TOP 10 DOMAINS:
{top_domains_text}

TOP 20 CONTACTS:
{top_contacts_text}

Full list in: all_external_contacts_sep_nov2025.csv

Best regards,
Claude Code
"""

        result = send_email(
            to='tanya.raghav@intoglo.com',
            subject=f'All External Contacts Sep-Nov 2025 - {len(contacts_sorted)} contacts found',
            body=email_body
        )

        print(f"\n{'✓' if result else '✗'} Email sent to tanya.raghav@intoglo.com")
    else:
        print("No external contacts found.")


if __name__ == '__main__':
    main()
