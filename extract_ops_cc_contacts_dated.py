"""
Gmail External Contact Extractor - ops@intoglo.com CC Filter with Date Range
Extracts external email contacts from specific senders with strict CC filter

DATE RANGE: December 2025 to March 20, 2026

SEARCH CRITERIA:
- From: vinita@intoglo.com OR nitish.dua@intoglo.com OR tanya.raghav@intoglo.com
- Date: December 2025 - March 20, 2026

CC FILTER (Strict):
- Only emails where ops@intoglo.com is in CC field
- Skip if ops@intoglo.com is in To or BCC

EXTRACTION:
- Extract all To and CC recipients

EXCLUSIONS:
- intoglo.com, maersk.com, hlag.com domains

OUTPUT:
- Email, domain, sender, subject, date as CSV
"""

import csv
from email.utils import getaddresses
from gmail_integration import GmailClient
from collections import defaultdict

# Configuration
TARGET_SENDERS = ['vinita@intoglo.com', 'nitish.dua@intoglo.com', 'tanya.raghav@intoglo.com']
EXCLUDED_DOMAINS = ['intoglo.com', 'maersk.com', 'hlag.com', 'hapag-lloyd.com', 'cma-cgm.com']

# Date range
START_DATE = '01-Dec-2025'
END_DATE = '20-Mar-2026'


def parse_email_addresses(email_string):
    """Parse email addresses from header string"""
    if not email_string:
        return []
    parsed = getaddresses([email_string])
    return [email.lower().strip() for name, email in parsed if email]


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
    """Check if ops@intoglo.com is specifically in CC field"""
    if not cc_field:
        return False
    cc_emails = parse_email_addresses(cc_field)
    return 'ops@intoglo.com' in cc_emails


def extract_sender_email(from_field):
    """Extract clean email address from From field"""
    if not from_field:
        return ''
    emails = parse_email_addresses(from_field)
    return emails[0] if emails else from_field.lower()


def extract_external_contacts():
    """Extract external contacts from filtered emails"""

    client = GmailClient()

    print("Gmail External Contact Extractor (ops@intoglo.com CC Filter)")
    print("=" * 80)
    print(f"DATE RANGE: {START_DATE} to {END_DATE}")
    print()
    print("SEARCH CRITERIA:")
    print(f"  From: {' OR '.join(TARGET_SENDERS)}")
    print(f"  CC: ops@intoglo.com (strict)")
    print(f"  Excluding domains: {', '.join(EXCLUDED_DOMAINS)}")
    print()

    # Fetch emails from each sender with date filter
    all_emails = []
    for sender in TARGET_SENDERS:
        print(f"Fetching emails from {sender} ({START_DATE} to {END_DATE})...")

        # IMAP search with date range
        search_criteria = f'FROM "{sender}" SINCE {START_DATE} BEFORE 21-Mar-2026'

        emails = client.search_emails(criteria=search_criteria, limit=500)
        print(f"  Found {len(emails)} emails")
        all_emails.extend(emails)

    print(f"\nTotal emails fetched: {len(all_emails)}")
    print("Applying CC filter (ops@intoglo.com must be in CC)...\n")

    # Filter and extract contacts
    matching_emails = []
    contact_records = []  # Store each occurrence

    for email in all_emails:
        # Check if ops@intoglo.com is in CC (strict)
        cc_field = email.get('cc') or ''
        to_field = email.get('to') or ''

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

        # Get sender info
        sender_email = extract_sender_email(email.get('from', ''))

        # Collect external contacts
        for recipient in all_recipients:
            if recipient and not is_excluded_domain(recipient):
                contact_records.append({
                    'email': recipient,
                    'domain': extract_domain(recipient),
                    'sender': sender_email,
                    'subject': email.get('subject', 'N/A'),
                    'date': email.get('date', 'N/A')
                })

    print(f"✓ Found {len(matching_emails)} emails matching criteria")
    print(f"✓ Extracted {len(contact_records)} contact records (including duplicates)")

    # Deduplicate contacts
    unique_contacts = {}
    for record in contact_records:
        email_addr = record['email']
        if email_addr not in unique_contacts:
            unique_contacts[email_addr] = record
            unique_contacts[email_addr]['count'] = 1
        else:
            unique_contacts[email_addr]['count'] += 1

    print(f"✓ {len(unique_contacts)} unique external contacts\n")

    return list(unique_contacts.values()), matching_emails, contact_records


def save_to_csv(contacts, all_records, filename='ops_cc_external_contacts_dec2025_mar2026.csv'):
    """Save extracted contacts to CSV"""

    if not contacts:
        print("No contacts to save")
        return

    # Save unique contacts summary
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['email', 'domain', 'count', 'sender', 'subject', 'date']
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(contacts)

    print(f"✓ Unique contacts saved to: {filename}")

    # Save detailed records (all occurrences)
    detailed_filename = filename.replace('.csv', '_detailed.csv')
    with open(detailed_filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['email', 'domain', 'sender', 'subject', 'date']
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(all_records)

    print(f"✓ Detailed records saved to: {detailed_filename}")


def main():
    """Main extraction function"""

    # Extract contacts
    contacts, matching_emails, all_records = extract_external_contacts()

    if contacts:
        # Sort by frequency
        contacts_sorted = sorted(contacts, key=lambda x: x['count'], reverse=True)

        # Display summary
        print("=" * 80)
        print(f"EXTRACTION SUMMARY (Dec 2025 - Mar 20, 2026)")
        print("=" * 80)
        print(f"Emails matching criteria: {len(matching_emails)}")
        print(f"Total contact records: {len(all_records)}")
        print(f"Unique external contacts: {len(contacts_sorted)}")
        print()

        # Group by domain
        domains = defaultdict(int)
        for contact in contacts_sorted:
            domains[contact['domain']] += contact['count']

        print("Top Domains by Email Count:")
        print("-" * 80)
        for i, (domain, count) in enumerate(sorted(domains.items(), key=lambda x: x[1], reverse=True)[:10], 1):
            print(f"{i}. {domain} - {count} emails")

        print()
        print("Top 20 Most Frequent Contacts:")
        print("-" * 80)
        for i, contact in enumerate(contacts_sorted[:20], 1):
            print(f"{i}. {contact['email']} ({contact['domain']}) - {contact['count']} emails")
            print(f"   Last seen: {contact['subject'][:70]}")

        # Save to CSV
        print()
        print("=" * 80)
        save_to_csv(contacts_sorted, all_records)

        # Send email with results
        from gmail_integration import send_email

        print()
        print("Sending results to tanya.raghav@intoglo.com...")

        top_domains_text = '\n'.join([f"{i}. {d} ({c} emails)" for i, (d, c) in enumerate(sorted(domains.items(), key=lambda x: x[1], reverse=True)[:5], 1)])
        top_contacts_text = '\n'.join([f"{i}. {c['email']} ({c['count']} emails)" for i, c in enumerate(contacts_sorted[:15], 1)])

        email_body = f"""Hi Tanya,

External email contact extraction complete!

DATE RANGE: December 2025 - March 20, 2026

SEARCH CRITERIA:
✓ From: vinita@intoglo.com, nitish.dua@intoglo.com, tanya.raghav@intoglo.com
✓ CC: ops@intoglo.com (strict - only in CC field)
✓ Excluded: {', '.join(EXCLUDED_DOMAINS)}

SUMMARY:
• Matching emails: {len(matching_emails)}
• Total contact records: {len(all_records)}
• Unique external contacts: {len(contacts_sorted)}

TOP 5 DOMAINS:
{top_domains_text}

TOP 15 CONTACTS:
{top_contacts_text}

FILES CREATED:
• ops_cc_external_contacts_dec2025_mar2026.csv (unique contacts with count)
• ops_cc_external_contacts_dec2025_mar2026_detailed.csv (all occurrences)

Best regards,
Claude Code
"""

        result = send_email(
            to='tanya.raghav@intoglo.com',
            subject=f'External Contacts Dec 2025-Mar 2026 - {len(contacts_sorted)} contacts',
            body=email_body
        )

        if result:
            print("✓ Email sent successfully!")
        else:
            print("✗ Failed to send email")

    else:
        print()
        print("=" * 80)
        print("NO EXTERNAL CONTACTS FOUND")
        print("=" * 80)
        print()
        print("Possible reasons:")
        print("1. No emails from the specified senders have ops@intoglo.com in CC during this period")
        print("2. ops@intoglo.com is in To field instead of CC")
        print("3. All recipients are from excluded domains")


if __name__ == '__main__':
    main()
