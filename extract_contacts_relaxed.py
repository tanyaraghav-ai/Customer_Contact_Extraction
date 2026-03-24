"""
Extract external contacts from Kiran & Yash emails (relaxed filter)
Without the ops@intoglo.com CC requirement
"""

import csv
from email.utils import getaddresses
from gmail_integration import GmailClient

EXCLUDED_DOMAINS = ['intoglo.com', 'maersk.com', 'hlag.com', 'hapag-lloyd.com', 'cma-cgm.com']
TARGET_SENDERS = ['kiran.bisht@intoglo.com', 'yash.joshi@intoglo.com']


def parse_email_addresses(email_string):
    """Parse email addresses from header string"""
    if not email_string:
        return []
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


def main():
    client = GmailClient()

    print("Extracting external contacts from Kiran & Yash emails")
    print("=" * 80)

    external_contacts = {}

    for sender in TARGET_SENDERS:
        print(f"\nProcessing emails from {sender}...")
        emails = client.search_emails(criteria=f'FROM "{sender}"', limit=100)
        print(f"Found {len(emails)} emails")

        for email in emails:
            to_field = email.get('to') or ''
            cc_field = email.get('cc') or ''

            all_recipients = []
            all_recipients.extend(parse_email_addresses(to_field))
            all_recipients.extend(parse_email_addresses(cc_field))

            for recipient in all_recipients:
                if recipient and not is_excluded_domain(recipient):
                    if recipient not in external_contacts:
                        external_contacts[recipient] = {
                            'email': recipient,
                            'domain': extract_domain(recipient),
                            'first_seen_sender': email.get('from', ''),
                            'first_seen_subject': email.get('subject', 'N/A')[:100],
                            'first_seen_date': email.get('date', 'N/A'),
                            'count': 1
                        }
                    else:
                        external_contacts[recipient]['count'] += 1

    contacts_sorted = sorted(external_contacts.values(), key=lambda x: x['count'], reverse=True)

    print(f"\n{'=' * 80}")
    print(f"Total external contacts found: {len(contacts_sorted)}")
    print(f"{'=' * 80}\n")

    print("Top 20 Most Frequent Contacts:")
    print("-" * 80)
    for i, contact in enumerate(contacts_sorted[:20], 1):
        print(f"{i}. {contact['email']} ({contact['domain']}) - {contact['count']} emails")

    # Save to CSV
    filename = 'external_contacts_relaxed.csv'
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['email', 'domain', 'count', 'first_seen_sender', 'first_seen_subject', 'first_seen_date']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(contacts_sorted)

    print(f"\n✓ Full list saved to: {filename}")

    # Send email
    from gmail_integration import send_email

    email_body = f"""Hi Tanya,

External contact extraction complete (relaxed filter - no ops@ CC requirement)!

Summary:
- Emails processed: From kiran.bisht@intoglo.com and yash.joshi@intoglo.com
- Unique external contacts: {len(contacts_sorted)}
- Excluded domains: {', '.join(EXCLUDED_DOMAINS)}

Top 10 contacts by frequency:
{chr(10).join([f"{i}. {c['email']} ({c['count']} emails)" for i, c in enumerate(contacts_sorted[:10], 1)])}

Full results: external_contacts_relaxed.csv

Best regards,
Claude Code
"""

    result = send_email(
        to='tanya.raghav@intoglo.com',
        subject=f'External Contacts Extracted - {len(contacts_sorted)} contacts (Relaxed Filter)',
        body=email_body
    )

    if result:
        print("\n✓ Results emailed to tanya.raghav@intoglo.com")


if __name__ == '__main__':
    main()
