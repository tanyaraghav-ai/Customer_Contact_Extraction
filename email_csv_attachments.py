"""
Email CSV files as attachments
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from dotenv import load_dotenv

# Load credentials
load_dotenv('/opt/intoglo/tanya/.env')

def send_email_with_attachments(to_email, subject, body, file_paths):
    """Send email with multiple CSV attachments"""

    from_email = os.getenv('GMAIL_USER')
    password = os.getenv('GMAIL_APP_PASSWORD').replace(' ', '')

    # Create message
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject

    # Add body
    msg.attach(MIMEText(body, 'plain'))

    # Attach files
    for file_path in file_paths:
        if os.path.exists(file_path):
            filename = os.path.basename(file_path)

            with open(file_path, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename= {filename}')
                msg.attach(part)

            print(f"  ✓ Attached: {filename}")
        else:
            print(f"  ✗ File not found: {file_path}")

    # Send email
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False


if __name__ == '__main__':
    print("Sending CSV files via email...")
    print()

    # List of CSV files to send
    csv_files = [
        '/opt/intoglo/tanya/all_external_contacts_dec2025_mar2026.csv',
        '/opt/intoglo/tanya/external_contacts_relaxed.csv',
        '/opt/intoglo/tanya/ops_cc_external_contacts.csv',
        '/opt/intoglo/tanya/ops_cc_external_contacts_detailed.csv'
    ]

    subject = "Your Gmail Contact Extraction CSV Files"
    body = """Hi Tanya,

Attached are all the CSV files from your Gmail contact extraction:

1. all_external_contacts_dec2025_mar2026.csv
   - Dec 2025 - Mar 2026, all 164 external contacts from vinita, nitish, tanya

2. external_contacts_relaxed.csv
   - 40 contacts from kiran.bisht and yash.joshi emails

3. ops_cc_external_contacts.csv
   - 4 unique contacts with ops@intoglo.com in CC (CVSPL team)

4. ops_cc_external_contacts_detailed.csv
   - Detailed records for ops@ CC filter (all 40 occurrences)

You can open these files in Excel, Google Sheets, or any spreadsheet application.

Best regards,
Claude Code
"""

    result = send_email_with_attachments(
        to_email='tanya.raghav@intoglo.com',
        subject=subject,
        body=body,
        file_paths=csv_files
    )

    if result:
        print()
        print("✓ All CSV files emailed to tanya.raghav@intoglo.com!")
    else:
        print()
        print("✗ Failed to send email")
