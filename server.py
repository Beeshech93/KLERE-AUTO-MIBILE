import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from twilio.rest import Client

load_dotenv()

app = Flask(__name__, static_folder='.', static_url_path='')

ROOT = Path(__file__).parent.resolve()

@app.get('/health')
def health():
    return jsonify({'status': 'ok'})


@app.post('/api/booking')
def booking():
    data = request.get_json(silent=True) or {}
    name = data.get('name', 'Non fourni')
    phone = data.get('phone', 'Non fourni')
    service = data.get('service', 'Non spécifié')
    time_value = data.get('time', 'Non spécifiée')
    message = data.get('message', 'Aucun message')

    recipient_email = os.getenv('NOTIFICATION_EMAIL', 'alixetienne89@gmail.com')
    whatsapp_to = os.getenv('WHATSAPP_TO', '+15069220363')

    subject = f"Nouvelle demande de réservation - {service}"
    text = (
        f"Bonjour,\n\nVous avez une nouvelle demande de réservation :\n\n"
        f"Nom: {name}\n"
        f"Téléphone: {phone}\n"
        f"Service: {service}\n"
        f"Date/heure: {time_value}\n"
        f"Message: {message}\n"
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
            msg['Subject'] = subject
            msg['From'] = smtp_from
            msg['To'] = recipient_email
            msg.set_content(text)

            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)

            email_sent = True
        except Exception as exc:
            print('Email notification failed:', exc)

    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    whatsapp_from = os.getenv('TWILIO_WHATSAPP_FROM')

    if account_sid and auth_token and whatsapp_from:
        try:
            client = Client(account_sid, auth_token)
            client.messages.create(
                from_=whatsapp_from,
                to=f'whatsapp:{whatsapp_to}',
                body=(
                    f"Nouvelle demande de réservation pour {service}. "
                    f"Contact: {phone}. Message: {message}"
                ),
            )
            whatsapp_sent = True
        except Exception as exc:
            print('WhatsApp notification failed:', exc)

    return jsonify({
        'success': True,
        'message': 'Votre demande a bien été reçue. Nous vous contacterons bientôt.',
        'notifications': {
            'email': 'envoyé' if email_sent else 'en attente de configuration',
            'whatsapp': 'envoyé' if whatsapp_sent else 'en attente de configuration',
        },
    })


@app.route('/')
def index():
    return send_from_directory(ROOT, 'index.html')


@app.route('/<path:path>')
def static_file(path):
    return send_from_directory(ROOT, path)


if __name__ == '__main__':
    port = int(os.getenv('PORT', '8000'))
    app.run(host='0.0.0.0', port=port, debug=False)
