import json
from models.client import Client
from models.contact import Contact
from template_engine import render_template


class ContactController:
    """Controller for contact-related actions."""

    @staticmethod
    def list_contacts():
        """GET /contacts - Display list of all contacts."""
        contacts = Contact.all()

        contact_list = []
        for row in contacts:
            contact_list.append({
                'id': row['id'],
                'name': row['name'],
                'surname': row['surname'],
                'email': row['email'],
                'full_name': f"{row['surname']} {row['name']}",
                'client_count': row['client_count'],
            })

        html = render_template('contact_list.html', {
            'contacts': contact_list,
            'has_contacts': len(contact_list) > 0,
            'active_page': 'contacts',
        })
        return 200, html, 'text/html'

    @staticmethod
    def create_form():
        """GET /contacts/create - Show create contact form."""
        html = render_template('contact_form.html', {
            'contact': None,
            'is_edit': False,
            'clients': [],
            'available_clients': [],
            'has_clients': False,
            'has_available_clients': False,
            'active_page': 'contacts',
        })
        return 200, html, 'text/html'

    @staticmethod
    def create_contact(body):
        """POST /contacts/create - Create a new contact (AJAX)."""
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return 400, json.dumps({'success': False, 'error': 'Invalid request.'}), 'application/json'

        name = data.get('name', '').strip()
        surname = data.get('surname', '').strip()
        email = data.get('email', '').strip()

        # Server-side validation
        error = ContactController._validate(name, surname, email)
        if error:
            return 400, json.dumps({'success': False, 'error': error}), 'application/json'

        contact = Contact(name=name, surname=surname, email=email)
        contact.save()

        return 200, json.dumps({
            'success': True,
            'contact_id': contact.id,
            'redirect_url': f'/contacts/{contact.id}/edit',
        }), 'application/json'

    @staticmethod
    def edit_form(contact_id):
        """GET /contacts/{id}/edit - Show edit contact form."""
        contact = Contact.find(contact_id)
        if not contact:
            return 404, '<h1>Contact not found</h1>', 'text/html'

        linked_clients = contact.get_linked_clients()
        available_clients = contact.get_available_clients()

        clients_list = []
        for row in linked_clients:
            clients_list.append({
                'id': row['id'],
                'name': row['name'],
                'client_code': row['client_code'],
            })

        available_list = []
        for row in available_clients:
            available_list.append({
                'id': row['id'],
                'name': row['name'],
                'client_code': row['client_code'],
            })

        html = render_template('contact_form.html', {
            'contact': {
                'id': contact.id,
                'name': contact.name,
                'surname': contact.surname,
                'email': contact.email,
            },
            'is_edit': True,
            'clients': clients_list,
            'available_clients': available_list,
            'has_clients': len(clients_list) > 0,
            'has_available_clients': len(available_list) > 0,
            'active_page': 'contacts',
        })
        return 200, html, 'text/html'

    @staticmethod
    def update_contact(contact_id, body):
        """POST /contacts/{id}/edit - Update an existing contact (AJAX)."""
        contact = Contact.find(contact_id)
        if not contact:
            return 404, json.dumps({'success': False, 'error': 'Contact not found.'}), 'application/json'

        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return 400, json.dumps({'success': False, 'error': 'Invalid request.'}), 'application/json'

        name = data.get('name', '').strip()
        surname = data.get('surname', '').strip()
        email = data.get('email', '').strip()

        error = ContactController._validate(name, surname, email, exclude_id=contact.id)
        if error:
            return 400, json.dumps({'success': False, 'error': error}), 'application/json'

        contact.name = name
        contact.surname = surname
        contact.email = email
        contact.save()

        return 200, json.dumps({'success': True}), 'application/json'

    @staticmethod
    def link_client(contact_id, body):
        """POST /contacts/{id}/link-client - Link a client to a contact (AJAX)."""
        contact = Contact.find(contact_id)
        if not contact:
            return 404, json.dumps({'success': False, 'error': 'Contact not found.'}), 'application/json'

        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return 400, json.dumps({'success': False, 'error': 'Invalid request.'}), 'application/json'

        client_id = data.get('client_id')
        if not client_id:
            return 400, json.dumps({'success': False, 'error': 'Client ID is required.'}), 'application/json'

        client = Client.find(client_id)
        if not client:
            return 404, json.dumps({'success': False, 'error': 'Client not found.'}), 'application/json'

        try:
            contact.link_client(client_id)
        except Exception:
            return 400, json.dumps({'success': False, 'error': 'Client is already linked.'}), 'application/json'

        return 200, json.dumps({
            'success': True,
            'client': {
                'id': client.id,
                'name': client.name,
                'client_code': client.client_code,
            }
        }), 'application/json'

    @staticmethod
    def unlink_client(contact_id, client_id):
        """POST /contacts/{contact_id}/unlink-client/{client_id} - Unlink (AJAX)."""
        contact = Contact.find(contact_id)
        if not contact:
            return 404, json.dumps({'success': False, 'error': 'Contact not found.'}), 'application/json'

        contact.unlink_client(client_id)

        return 200, json.dumps({'success': True}), 'application/json'

    @staticmethod
    def _validate(name, surname, email, exclude_id=None):
        """Validate contact form data. Returns error string or None."""
        if not name:
            return 'Name is required.'
        if not surname:
            return 'Surname is required.'
        if not email:
            return 'Email is required.'
        if not Contact.is_valid_email(email):
            return 'Please enter a valid email address.'
        if Contact.email_exists(email, exclude_id=exclude_id):
            return 'A contact with this email address already exists.'
        return None
