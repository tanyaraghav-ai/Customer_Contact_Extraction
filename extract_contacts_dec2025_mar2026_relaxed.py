"""
Gmail External Contact Extractor - RELAXED (ops@ in To OR CC)
Date Range: December 2025 - March 20, 2026

SEARCH CRITERIA:
- From: vinita@intoglo.com OR nitish.dua@intoglo.com OR tanya.raghav@intoglo.com
- ops@intoglo.com in To OR CC (relaxed - not strict CC only)
- Date: Dec 2025 - Mar 20, 2026
"""

import csv
from email.utils import getaddresses
from gmail_integration import GmailClient
from collections import defaultdict

TARGET_SENDERS = ['vinita@intoglo.com', 'nitish.dua@intoglo.com', 'tanya.raghav@intoglo.com']
EXCLUDED_DOMAINS = ['intoglo.com', 'maersk.com', 'hlag.com', 'hapag-lloyd.com', 'cma-cgm.com']
START_DATE = '01-Dec-2025'
END_DATE = '20-Mar-2026'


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

    print("Gmail External Contact Extractor (RELAXED - ops@ in To OR CC)")
    print("=" * 80)
    print(f"DATE RANGE: {START_DATE} to {END_DATE}")
    print(f"From: {', '.join(TARGET_SENDERS)}")
    print(f"Filter: ops@intoglo.com in To OR CC")
    print(f"Excluded: {', '.join(EXCLUDED_DOMAINS)}\n")

    all_emails = []
    for sender in TARGET_SENDERS:
        print(f"Fetching emails from {sender}...")
        search_criteria = f'FROM "{sender}" SINCE {START_DATE} BEFORE 21-Mar-2026'
        emails = client.search_emails(criteria=search_criteria, limit=500)
        print(f"  Found {len(emails)} emails")
        all_emails.extend(emails)

    print(f"\nTotal emails: {len(all_emails)}")
    print("Filtering for ops@intoglo.com in To or CC...\n")

    matching_emails = []
    contact_records = []

    for email in all_emails:
        cc_field = (email.get('cc') or '').lower()
        to_field = (email.get('to') or '').lower()

        # Check if ops@intoglo.com is in To OR CC
        if 'ops@intoglo.com' not in to_field and 'ops@intoglo.com' not in cc_field:
            continue

        matching_emails.append(email)

        # Extract recipients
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
                    'subject': email.get('subject', 'N/A'),
                    'date': email.get('date', 'N/A')
                })

    print(f"✓ {len(matching_emails)} emails with ops@ in To/CC")
    print(f"✓ {len(contact_records)} contact records\n")

    # Deduplicate
    unique_contacts = {}
    for record in contact_records:
        email_addr = record['email']
        if email_addr not in unique_contacts:
            unique_contacts[email_addr] = record
            unique_contacts[email_addr]['count'] = 1
        else:
            unique_contacts[email_addr]['count'] += 1

    contacts_sorted = sorted(unique_contacts.values(), key=lambda x: x['count'], reverse=True)

    print("=" * 80)
    print(f"RESULTS (Dec 2025 - Mar 20, 2026)")
    print("=" * 80)
    print(f"Matching emails: {len(matching_emails)}")
    print(f"Unique external contacts: {len(contacts_sorted)}\n")

    if contacts_sorted:
        # Group by domain
        domains = defaultdict(int)
        for contact in contacts_sorted:
            domains[contact['domain']] += contact['count']

        print("Top Domains:")
        print("-" * 80)
        for i, (domain, count) in enumerate(sorted(domains.items(), key=lambda x: x[1], reverse=True)[:10], 1):
            print(f"{i}. {domain} - {count} emails")

        print(f"\nTop 20 Contacts:")
        print("-" * 80)
        for i, contact in enumerate(contacts_sorted[:20], 1):
            print(f"{i}. {contact['email']} ({contact['domain']}) - {contact['count']} emails")

        # Save CSV
        filename = 'external_contacts_dec2025_mar2026_relaxed.csv'
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['email', 'domain', 'count', 'sender', 'subject', 'date']
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(contacts_sorted)

        print(f"\n✓ Saved to: {filename}")

        # Send email
        from gmail_integration import send_email

        top_domains_text = '\\n'.join([f"{i}. {d} ({c} emails)" for i, (d, c) in enumerate(sorted(domains.items(), key=lambda x: x[1], reverse=True)[:5], 1)])
        top_contacts_text = '\\n'.join([f"{i}. {c['email']} ({c['count']} emails)" for i, c in enumerate(contacts_sorted[:15], 1)])

        email_body = f"""Hi Tanya,

External contact extraction complete!

DATE RANGE: December 2025 - March 20, 2026
FILTER: ops@intoglo.com in To OR CC (relaxed)

SUMMARY:
• Emails with ops@: {len(matching_emails)}
• Unique external contacts: {len(contacts_sorted)}

TOP 5 DOMAINS:
{top_domains_text}

TOP 15 CONTACTS:
{top_contacts_text}

File: external_contacts_dec2025_mar2026_relaxed.csv

Best regards,
Claude Code
"""

        result = send_email(
            to='tanya.raghav@intoglo.com',
            subject=f'External Contacts Dec 2025-Mar 2026 - {len(contacts_sorted)} found (Relaxed Filter)',
            body=email_body
        )

        print(f"\n{'✓' if result else '✗'} Email sent to tanya.raghav@intoglo.com")
    else:
        print("No external contacts found.")


if __name__ == '__main__':
    main()
