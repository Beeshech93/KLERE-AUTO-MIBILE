const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const nodemailer = require('nodemailer');

dotenv.config();

const app = express();
const port = process.env.PORT || 3000;

app.use(cors());
app.use(express.json({ limit: '1mb' }));
app.use(express.static(__dirname));

app.get('/health', (_req, res) => {
  res.json({ status: 'ok' });
});

app.post('/api/booking', async (req, res) => {
  const { name, phone, service, time, message } = req.body || {};

  const recipientEmail = process.env.NOTIFICATION_EMAIL || 'alixetienne89@gmail.com';
  const whatsappTo = process.env.WHATSAPP_TO || '+15069220363';
  const bookingDetails = [
    `Nom: ${name || 'Non fourni'}`,
    `Téléphone: ${phone || 'Non fourni'}`,
    `Service: ${service || 'Non spécifié'}`,
    `Date/heure: ${time || 'Non spécifiée'}`,
    `Message: ${message || 'Aucun message'}`,
  ].join('\n');

  const subject = `Nouvelle demande de réservation - ${service || 'Service'}`;
  const text = `Bonjour,\n\nVous avez une nouvelle demande de réservation :\n\n${bookingDetails}`;
  const html = `
    <h3>Nouvelle demande de réservation</h3>
    <p><strong>Nom :</strong> ${name || 'Non fourni'}</p>
    <p><strong>Téléphone :</strong> ${phone || 'Non fourni'}</p>
    <p><strong>Service :</strong> ${service || 'Non spécifié'}</p>
    <p><strong>Date/heure :</strong> ${time || 'Non spécifiée'}</p>
    <p><strong>Message :</strong> ${message || 'Aucun message'}</p>
  `;

  let emailSent = false;
  let whatsappSent = false;

  if (process.env.SMTP_HOST && process.env.SMTP_USER && process.env.SMTP_PASS) {
    try {
      const transporter = nodemailer.createTransport({
        host: process.env.SMTP_HOST,
        port: Number(process.env.SMTP_PORT || 587),
        secure: false,
        auth: {
          user: process.env.SMTP_USER,
          pass: process.env.SMTP_PASS,
        },
      });

      await transporter.sendMail({
        from: process.env.SMTP_FROM || process.env.SMTP_USER,
        to: recipientEmail,
        subject,
        text,
        html,
      });

      emailSent = true;
    } catch (error) {
      console.error('Failed to send email notification:', error);
    }
  }

  if (process.env.TWILIO_ACCOUNT_SID && process.env.TWILIO_AUTH_TOKEN && process.env.TWILIO_WHATSAPP_FROM) {
    try {
      const twilio = require('twilio');
      const client = twilio(process.env.TWILIO_ACCOUNT_SID, process.env.TWILIO_AUTH_TOKEN);
      await client.messages.create({
        from: process.env.TWILIO_WHATSAPP_FROM,
        to: `whatsapp:${whatsappTo}`,
        body: `Nouvelle demande de réservation pour ${service || 'service'}. Contact: ${phone || 'Non fourni'}. Message: ${message || 'Aucun message'}`,
      });
      whatsappSent = true;
    } catch (error) {
      console.error('Failed to send WhatsApp notification:', error);
    }
  }

  res.json({
    success: true,
    message: 'Votre demande a bien été reçue. Nous vous contacterons bientôt.',
    notifications: {
      email: emailSent ? 'envoyé' : 'en attente de configuration',
      whatsapp: whatsappSent ? 'envoyé' : 'en attente de configuration',
    },
  });
});

app.listen(port, () => {
  console.log(`Server running at http://localhost:${port}`);
});
