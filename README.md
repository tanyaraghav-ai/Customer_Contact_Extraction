# Customer Contact Extraction

Gmail-based external contact extraction system for Intoglo freight forwarding operations.

## Overview

This project extracts and analyzes external business contacts from Gmail using IMAP, designed specifically for freight forwarding workflow optimization. It identifies customers, partners, and service providers from email communications.

## Features

- **Gmail Integration** - IMAP/SMTP connection with app password authentication
- **Contact Extraction** - Extracts external email addresses from To/CC fields
- **Domain Filtering** - Excludes internal and carrier domains (intoglo.com, maersk.com, etc.)
- **Flexible Filters** - Multiple search criteria (sender, CC field, date range)
- **CSV Export** - Deduplicated contact lists with frequency counts
- **Email Reports** - Automated summary delivery

## Project Structure

```
Customer_Contact_Extraction/
├── gmail_integration.py              # Core Gmail IMAP/SMTP module
├── gmail_monitor.py                  # Email monitoring & data extraction
├── gmail_examples.py                 # Usage examples
├── extract_ops_cc_contacts.py        # ops@intoglo.com CC filter extraction
├── extract_contacts_relaxed.py       # Relaxed filter (no ops@ requirement)
├── extract_all_contacts_dec2025_mar2026.py  # Date-range extraction
├── email_csv_attachments.py          # Email CSV files as attachments
├── README.md                         # This file
├── .env                              # Gmail credentials (not committed)
└── .gitignore                        # Git ignore rules
```

## Setup

### Prerequisites

- Python 3.x
- Gmail account with App Password enabled
- Required packages: `python-dotenv`

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/Customer_Contact_Extraction.git
cd Customer_Contact_Extraction
```

2. Create `.env` file with Gmail credentials:
```
GMAIL_USER=your.email@intoglo.com
GMAIL_APP_PASSWORD=your app password
```

3. Install dependencies:
```bash
pip install python-dotenv
```

## Usage

### Quick Start

```python
from gmail_integration import get_recent_emails, get_unread_emails

# Get recent emails
emails = get_recent_emails(count=10)

# Get unread emails
unread = get_unread_emails(count=20)
```

### Extract Contacts with Filters

```bash
# Extract with ops@intoglo.com CC filter
python3 extract_ops_cc_contacts.py

# Extract all contacts (no filter)
python3 extract_contacts_relaxed.py

# Extract for specific date range
python3 extract_all_contacts_dec2025_mar2026.py
```

### Email Results

```bash
# Send CSV files via email
python3 email_csv_attachments.py
```

## Search Filters

### Strict ops@ CC Filter
- FROM: vinita@intoglo.com, nitish.dua@intoglo.com, tanya.raghav@intoglo.com
- CC: ops@intoglo.com (strict - must be in CC field only)
- Excludes: intoglo.com, maersk.com, hlag.com

### Relaxed Filter
- FROM: kiran.bisht@intoglo.com, yash.joshi@intoglo.com
- No CC requirement
- Extracts all external contacts

### Date Range Filter
- Customizable date ranges (e.g., Dec 2025 - Mar 2026)
- IMAP SINCE/BEFORE criteria

## Output

All scripts generate CSV files with:
- `email` - Contact email address
- `domain` - Domain name
- `count` - Frequency of occurrence
- `sender` - Original sender
- `subject` - Email subject
- `date` - Email date

## Security

- **Never commit `.env` file** - Contains sensitive credentials
- App passwords used instead of main Gmail password
- All secrets in `.gitignore`

## Use Cases

1. **Client Identification** - Discover active customers and partners
2. **CRM Building** - Populate contact databases
3. **Communication Analysis** - Understand external touchpoints
4. **Partner Discovery** - Identify service providers (CHAs, carriers)
5. **Lead Generation** - Extract potential business contacts

## Results Example

For Dec 2025 - Mar 2026:
- **164 unique external contacts** extracted
- Top company: Gokul Group (80 emails, 5 contacts)
- Top contact: bhaskar.jha@gokulgroup.com (28 emails)

## License

Internal use for Intoglo Technologies Inc.

## Author

Built with Claude Code for Tanya Raghav @ Intoglo
