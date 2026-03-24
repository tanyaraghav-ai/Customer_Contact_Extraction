"""
Gmail Integration Examples
Usage examples for the Gmail integration
"""

from gmail_integration import GmailClient, get_recent_emails, get_unread_emails, send_email

# ===== EXAMPLE 1: Get recent emails =====
print("=== Recent Emails ===")
emails = get_recent_emails(count=5)
for email in emails:
    print(f"Subject: {email['subject']}")
    print(f"From: {email['from']}")
    print(f"Date: {email['date']}")
    print("-" * 80)

# ===== EXAMPLE 2: Get unread emails only =====
print("\n=== Unread Emails ===")
unread = get_unread_emails(count=10)
print(f"You have {len(unread)} unread emails")
for email in unread:
    print(f"- {email['subject']}")

# ===== EXAMPLE 3: Search for specific emails =====
print("\n=== Search for Booking Confirmations ===")
client = GmailClient()
booking_emails = client.search_emails(
    folder='INBOX',
    criteria='SUBJECT "booking"',
    limit=5
)
for email in booking_emails:
    print(f"- {email['subject']}")

# ===== EXAMPLE 4: Search by sender =====
print("\n=== Emails from Maersk ===")
maersk_emails = client.search_emails(
    folder='INBOX',
    criteria='FROM "maersk.com"',
    limit=5
)
for email in maersk_emails:
    print(f"- {email['subject']}")

# ===== EXAMPLE 5: Get email body content =====
print("\n=== Full Email Content ===")
recent = get_recent_emails(count=1)
if recent:
    email = recent[0]
    print(f"Subject: {email['subject']}")
    print(f"From: {email['from']}")
    print(f"\nBody:\n{email['body']}")

# ===== EXAMPLE 6: Send an email (commented out for safety) =====
# send_email(
#     to='recipient@example.com',
#     subject='Test Email from Intoglo',
#     body='This is a test email sent via Gmail API integration.'
# )

# ===== EXAMPLE 7: Mark email as read/unread =====
# client.mark_as_read(email_id='12345', folder='INBOX')
# client.mark_as_unread(email_id='12345', folder='INBOX')

# ===== EXAMPLE 8: Advanced search - Unread emails from last 7 days =====
print("\n=== Recent Unread Emails ===")
recent_unread = client.search_emails(
    folder='INBOX',
    criteria='UNSEEN SINCE 13-Mar-2026',
    limit=10
)
print(f"Found {len(recent_unread)} unread emails from last week")

# ===== EXAMPLE 9: Search with multiple criteria =====
print("\n=== Booking Confirmations from Carriers ===")
carrier_bookings = client.search_emails(
    folder='INBOX',
    criteria='(OR FROM "maersk.com" FROM "hapag-lloyd.com" FROM "cma-cgm.com") SUBJECT "booking"',
    limit=5
)
for email in carrier_bookings:
    print(f"- {email['subject']}")
    print(f"  From: {email['from']}")
