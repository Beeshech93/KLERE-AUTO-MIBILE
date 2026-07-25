import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlencode, urlparse


class Handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != '/api/booking':
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get('Content-Length', '0'))
        body = self.rfile.read(length).decode('utf-8')
        data = json.loads(body or '{}')

        print('Booking received:', data)

        recipient = os.getenv('NOTIFICATION_EMAIL', 'alixetienne89@gmail.com')
        email_message = (
            f"Nouvelle réservation KLERE AUTO MOBILE\n"
            f"Nom: {data.get('name', 'Non fourni')}\n"
            f"Téléphone: {data.get('phone', 'Non fourni')}\n"
            f"Service: {data.get('service', 'Non spécifié')}\n"
            f"Date/heure: {data.get('time', 'Non spécifiée')}\n"
            f"Message: {data.get('message', 'Aucun message')}"
        )

        email_sent = False
        whatsapp_sent = False
        smtp_host = os.getenv('SMTP_HOST')
        smtp_user = os.getenv('SMTP_USER')
        smtp_password = os.getenv('SMTP_PASS')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        smtp_from = os.getenv('SMTP_FROM') or smtp_user

        if smtp_host and smtp_user and smtp_password:
            try:
                msg = EmailMessage()
                msg['Subject'] = 'Nouvelle réservation KLERE AUTO MOBILE'
                msg['From'] = smtp_from
                msg['To'] = recipient
                msg.set_content(email_message)
                with smtplib.SMTP(smtp_host, smtp_port) as server:
                    server.starttls()
                    server.login(smtp_user, smtp_password)
                    server.send_message(msg)
                email_sent = True
                print(f"Email sent to {recipient}")
            except Exception as exc:
                print('Email notification failed:', exc)
        else:
            print(f"Email notification target: {recipient}")
            print(email_message)

        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        whatsapp_from = os.getenv('TWILIO_WHATSAPP_FROM')
        whatsapp_to = os.getenv('WHATSAPP_TO', '+15069220363')
        if account_sid and auth_token and whatsapp_from:
            try:
                payload = urlencode({
                    'From': whatsapp_from,
                    'To': f'whatsapp:{whatsapp_to}',
                    'Body': f"Nouvelle réservation pour {data.get('service', 'service')}. Contact: {data.get('phone', 'Non fourni')}."
                }).encode()
                req = urllib.request.Request(
                    f'https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json',
                    data=payload,
                    headers={'Authorization': 'Basic ' + (account_sid + ':' + auth_token).encode().decode('latin-1')},
                    method='POST',
                )
                with urllib.request.urlopen(req) as response:
                    response.read()
                whatsapp_sent = True
                print('WhatsApp notification sent')
            except Exception as exc:
                print('WhatsApp notification failed:', exc)
        else:
            print('WhatsApp notification not configured')

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({
            'success': True,
            'message': 'Votre demande a bien été reçue. Nous vous contacterons bientôt.',
            'notifications': {
                'email': 'envoyé' if email_sent else 'en attente de configuration',
                'whatsapp': 'envoyé' if whatsapp_sent else 'en attente de configuration',
            },
        }).encode('utf-8'))


if __name__ == '__main__':
    port = int(os.getenv('PORT', '3000'))
    httpd = HTTPServer(('127.0.0.1', port), Handler)
    print(f'Starting notification server on port {port}')
    httpd.serve_forever()
