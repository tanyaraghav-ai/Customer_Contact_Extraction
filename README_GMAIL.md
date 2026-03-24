# Gmail Integration for Intoglo

## Setup Complete ✓

Your Gmail account `tanya.raghav@intoglo.com` is now integrated with Claude Code.

## Files Created

1. **`.env`** - Contains your Gmail credentials (secured, not committed to git)
2. **`gmail_integration.py`** - Main integration module
3. **`gmail_examples.py`** - Usage examples
4. **`.gitignore`** - Ensures secrets are never committed

## Quick Start

### Get Recent Emails
```python
from gmail_integration import get_recent_emails

emails = get_recent_emails(count=10)
for email in emails:
    print(email['subject'])
```

### Get Unread Emails
```python
from gmail_integration import get_unread_emails

unread = get_unread_emails(count=10)
for email in unread:
    print(f"{email['subject']} - {email['from']}")
```

### Send an Email
```python
from gmail_integration import send_email

send_email(
    to='recipient@example.com',
    subject='Your Subject',
    body='Your message here'
)
```

### Advanced Search
```python
from gmail_integration import GmailClient

client = GmailClient()

# Search by subject
emails = client.search_emails(
    criteria='SUBJECT "booking confirmation"',
    limit=10
)

# Search by sender
emails = client.search_emails(
    criteria='FROM "maersk.com"',
    limit=10
)

# Search unread emails
emails = client.search_emails(
    criteria='UNSEEN',
    limit=10
)

# Combine criteria
emails = client.search_emails(
    criteria='FROM "hapag-lloyd.com" SUBJECT "booking"',
    limit=5
)
```

## IMAP Search Criteria Examples

- `ALL` - All emails
- `UNSEEN` - Unread emails
- `SEEN` - Read emails
- `SUBJECT "text"` - Search in subject
- `FROM "email@domain.com"` - From specific sender
- `TO "email@domain.com"` - To specific recipient
- `SINCE 13-Mar-2026` - Since date
- `BEFORE 13-Mar-2026` - Before date
- `(OR criteria1 criteria2)` - Either criteria

## Use Cases for Freight Forwarding

### 1. Monitor Booking Confirmations
```python
client = GmailClient()
bookings = client.search_emails(
    criteria='(OR FROM "maersk.com" FROM "hapag-lloyd.com" FROM "cma-cgm.com") SUBJECT "booking"',
    limit=20
)
```

### 2. Track Unread Carrier Updates
```python
carrier_updates = client.search_emails(
    criteria='UNSEEN (OR FROM "maersk" FROM "hapag" FROM "cma")',
    limit=50
)
```

### 3. Extract Bill of Lading Details
```python
bol_emails = client.search_emails(
    criteria='SUBJECT "Bill of Lading"',
    limit=10
)

for email in bol_emails:
    # Parse BL number, container numbers, etc.
    body = email['body']
    # Apply extraction logic
```

### 4. Auto-respond to Inquiries
```python
inquiries = get_unread_emails(count=10)
for inquiry in inquiries:
    if 'quote' in inquiry['subject'].lower():
        # Extract details and send response
        send_email(
            to=inquiry['from'],
            subject=f"Re: {inquiry['subject']}",
            body="Thank you for your inquiry..."
        )
```

## Security Notes

- ✓ App password is stored in `.env` file
- ✓ `.env` is in `.gitignore` - never committed
- ✓ Only you can access `/opt/intoglo/tanya/.env`
- ⚠️ Never share the app password
- ⚠️ Never commit `.env` to git

## Next Steps

You can now:
1. Build email extraction pipelines for booking confirmations
2. Auto-track shipments from carrier emails
3. Extract BL numbers, container IDs, vessel details
4. Build automated email responses
5. Create alerts for important updates

## Testing

Run the test script:
```bash
python3 gmail_integration.py
```

Run examples:
```bash
python3 gmail_examples.py
```
