#!/usr/bin/env python3
"""
Gmail Monitor for Intoglo
Monitors Gmail for new emails and extracts key freight forwarding data
"""

import json
import re
from datetime import datetime
from gmail_integration import GmailClient

class EmailMonitor:
    def __init__(self):
        self.client = GmailClient()

    def get_new_emails(self, since_minutes: int = 60):
        """Get emails from last N minutes"""
        # IMAP doesn't support minute-level precision, so we get today's emails
        # and filter programmatically
        today = datetime.now().strftime('%d-%b-%Y')
        emails = self.client.search_emails(
            criteria=f'SINCE {today}',
            limit=100
        )
        return emails

    def extract_booking_info(self, email_body: str) -> dict:
        """Extract booking information from email body"""
        info = {}

        # Booking number patterns
        booking_patterns = [
            r'Booking\s*(?:No|Number|#)\s*:?\s*([A-Z0-9]+)',
            r'Booking\s*:?\s*([A-Z0-9]{8,})',
        ]
        for pattern in booking_patterns:
            match = re.search(pattern, email_body, re.IGNORECASE)
            if match:
                info['booking_number'] = match.group(1)
                break

        # Container numbers (4 letters + 7 digits)
        containers = re.findall(r'\b([A-Z]{4}\d{7})\b', email_body)
        if containers:
            info['containers'] = list(set(containers))

        # Vessel/Voyage
        vessel_patterns = [
            r'Vessel\s*:?\s*([A-Z\s]+)(?:/|\s+)Voyage\s*:?\s*([A-Z0-9]+)',
            r'V(?:essel)?/V(?:oyage)?\s*:?\s*([A-Z\s]+)/([A-Z0-9]+)',
        ]
        for pattern in vessel_patterns:
            match = re.search(pattern, email_body, re.IGNORECASE)
            if match:
                info['vessel'] = match.group(1).strip()
                info['voyage'] = match.group(2).strip()
                break

        # ETD/ETA dates
        date_pattern = r'(\d{1,2}[-/]\w{3,}[-/]\d{2,4}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})'

        etd_match = re.search(r'ETD\s*:?\s*(' + date_pattern + ')', email_body, re.IGNORECASE)
        if etd_match:
            info['etd'] = etd_match.group(1)

        eta_match = re.search(r'ETA\s*:?\s*(' + date_pattern + ')', email_body, re.IGNORECASE)
        if eta_match:
            info['eta'] = eta_match.group(1)

        # Port codes (3-letter codes in typical POL/POD context)
        pol_match = re.search(r'POL\s*:?\s*([A-Z]{5,}|[A-Z]{3})', email_body, re.IGNORECASE)
        if pol_match:
            info['pol'] = pol_match.group(1)

        pod_match = re.search(r'POD\s*:?\s*([A-Z]{5,}|[A-Z]{3})', email_body, re.IGNORECASE)
        if pod_match:
            info['pod'] = pod_match.group(1)

        return info

    def monitor_carrier_emails(self, carriers=['maersk.com', 'hapag-lloyd.com', 'cma-cgm.com']):
        """Monitor emails from specific carriers"""
        # Get all unseen emails and filter by carrier
        all_unread = self.client.search_emails(
            criteria='UNSEEN',
            limit=100
        )

        # Filter by carrier domain
        emails = [
            email for email in all_unread
            if any(carrier.lower() in email['from'].lower() for carrier in carriers)
        ]

        results = []
        for email in emails:
            extracted = self.extract_booking_info(email['body'])
            results.append({
                'email_id': email['id'],
                'subject': email['subject'],
                'from': email['from'],
                'date': email['date'],
                'extracted_data': extracted
            })

        return results

    def find_booking_confirmations(self):
        """Find booking confirmation emails"""
        emails = self.client.search_emails(
            criteria='SUBJECT "booking confirmation"',
            limit=20
        )

        confirmations = []
        for email in emails:
            extracted = self.extract_booking_info(email['body'])
            if extracted.get('booking_number'):
                confirmations.append({
                    'booking_number': extracted.get('booking_number'),
                    'containers': extracted.get('containers', []),
                    'vessel': extracted.get('vessel'),
                    'voyage': extracted.get('voyage'),
                    'pol': extracted.get('pol'),
                    'pod': extracted.get('pod'),
                    'etd': extracted.get('etd'),
                    'email_subject': email['subject'],
                    'email_from': email['from'],
                    'email_date': email['date']
                })

        return confirmations


def main():
    """Run email monitoring"""
    monitor = EmailMonitor()

    print("=== Monitoring Carrier Emails ===\n")
    carrier_emails = monitor.monitor_carrier_emails()

    print(f"Found {len(carrier_emails)} unread emails from carriers\n")

    for i, email_data in enumerate(carrier_emails, 1):
        print(f"{i}. {email_data['subject']}")
        print(f"   From: {email_data['from']}")
        print(f"   Date: {email_data['date']}")

        if email_data['extracted_data']:
            print(f"   Extracted Data:")
            for key, value in email_data['extracted_data'].items():
                print(f"     - {key}: {value}")
        print()

    print("\n=== Recent Booking Confirmations ===\n")
    bookings = monitor.find_booking_confirmations()

    print(f"Found {len(bookings)} booking confirmations with extracted data\n")

    for i, booking in enumerate(bookings[:5], 1):  # Show first 5
        print(f"{i}. Booking: {booking['booking_number']}")
        print(f"   Vessel/Voyage: {booking.get('vessel', 'N/A')}/{booking.get('voyage', 'N/A')}")
        print(f"   Route: {booking.get('pol', 'N/A')} → {booking.get('pod', 'N/A')}")
        print(f"   ETD: {booking.get('etd', 'N/A')}")
        print(f"   Containers: {', '.join(booking['containers']) if booking['containers'] else 'N/A'}")
        print()


if __name__ == '__main__':
    main()
