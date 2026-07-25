const form = document.getElementById('bookingForm');
const formMessage = document.getElementById('formMessage');

if (form) {
  form.addEventListener('submit', (event) => {
    const formData = new FormData(form);
    const name = formData.get('name')?.toString().trim() || '';
    const phone = formData.get('phone')?.toString().trim() || '';

    if (!name || !phone) {
      event.preventDefault();
      if (formMessage) {
        formMessage.textContent = 'Veuillez remplir votre nom et votre téléphone avant d’envoyer la demande.';
        formMessage.className = 'form-message error';
      }
      return;
    }

    const payload = {
      name,
      phone,
      service: formData.get('service')?.toString() || 'Non spécifié',
      time: formData.get('time')?.toString().trim() || 'Non spécifiée',
      message: formData.get('message')?.toString().trim() || 'Aucun message',
    };

    const whatsappText = encodeURIComponent(
      `Nouvelle demande de réservation pour ${payload.service}. Nom: ${payload.name}. Téléphone: ${payload.phone}. Date/heure: ${payload.time}. Message: ${payload.message}`
    );

    if (formMessage) {
      formMessage.textContent = 'Merci ! Votre demande est transmise. Nous vous contacterons bientôt.';
      formMessage.className = 'form-message success';
    }

    window.open(`https://wa.me/15069220363?text=${whatsappText}`, '_blank', 'noopener,noreferrer');
  });
}
