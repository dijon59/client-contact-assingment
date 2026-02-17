import json
from models.client import Client
from models.contact import Contact
from template_engine import render_template


class ClientController:
    """Controller for client-related actions."""

    @staticmethod
    def list_clients():
        """GET /clients - Display list of all clients."""
        clients = Client.all()

        client_list = []
        for row in clients:
            client_list.append({
                'id': row['id'],
                'name': row['name'],
                'client_code': row['client_code'],
                'contact_count': row['contact_count'],
            })

        html = render_template('client_list.html', {
            'clients': client_list,
            'has_clients': len(client_list) > 0,
            'active_page': 'clients',
        })
        return 200, html, 'text/html'

    @staticmethod
    def create_form():
        """GET /clients/create - Show create client form."""
        html = render_template('client_form.html', {
            'client': None,
            'is_edit': False,
            'contacts': [],
            'available_contacts': [],
            'has_contacts': False,
            'has_available_contacts': False,
            'active_page': 'clients',
        })
        return 200, html, 'text/html'

    @staticmethod
    def create_client(body):
        """POST /clients/create - Create a new client (AJAX)."""
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return 400, json.dumps({'success': False, 'error': 'Invalid request.'}), 'application/json'

        name = data.get('name', '').strip()

        if not name:
            return 400, json.dumps({'success': False, 'error': 'Name is required.'}), 'application/json'

        client = Client(name=name)
        client.save()

        return 200, json.dumps({
            'success': True,
            'client_id': client.id,
            'client_code': client.client_code,
            'redirect_url': f'/clients/{client.id}/edit',
        }), 'application/json'

    @staticmethod
    def edit_form(client_id):
        """GET /clients/{id}/edit - Show edit client form."""
        client = Client.find(client_id)
        if not client:
            return 404, '<h1>Client not found</h1>', 'text/html'

        linked_contacts = client.get_linked_contacts()
        available_contacts = client.get_available_contacts()

        contacts_list = []
        for row in linked_contacts:
            contacts_list.append({
                'id': row['id'],
                'full_name': f"{row['surname']} {row['name']}",
                'email': row['email'],
            })

        available_list = []
        for row in available_contacts:
            available_list.append({
                'id': row['id'],
                'full_name': f"{row['surname']} {row['name']}",
                'email': row['email'],
            })

        html = render_template('client_form.html', {
            'client': {
                'id': client.id,
                'name': client.name,
                'client_code': client.client_code,
            },
            'is_edit': True,
            'contacts': contacts_list,
            'available_contacts': available_list,
            'has_contacts': len(contacts_list) > 0,
            'has_available_contacts': len(available_list) > 0,
            'active_page': 'clients',
        })
        return 200, html, 'text/html'

    @staticmethod
    def update_client(client_id, body):
        """POST /clients/{id}/edit - Update an existing client (AJAX)."""
        client = Client.find(client_id)
        if not client:
            return 404, json.dumps({'success': False, 'error': 'Client not found.'}), 'application/json'

        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return 400, json.dumps({'success': False, 'error': 'Invalid request.'}), 'application/json'

        name = data.get('name', '').strip()

        if not name:
            return 400, json.dumps({'success': False, 'error': 'Name is required.'}), 'application/json'

        client.name = name
        client.save()

        return 200, json.dumps({
            'success': True,
            'client_code': client.client_code,
        }), 'application/json'

    @staticmethod
    def link_contact(client_id, body):
        """POST /clients/{id}/link-contact - Link a contact to a client (AJAX)."""
        client = Client.find(client_id)
        if not client:
            return 404, json.dumps({'success': False, 'error': 'Client not found.'}), 'application/json'

        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            return 400, json.dumps({'success': False, 'error': 'Invalid request.'}), 'application/json'

        contact_id = data.get('contact_id')
        if not contact_id:
            return 400, json.dumps({'success': False, 'error': 'Contact ID is required.'}), 'application/json'

        contact = Contact.find(contact_id)
        if not contact:
            return 404, json.dumps({'success': False, 'error': 'Contact not found.'}), 'application/json'

        try:
            client.link_contact(contact_id)
        except Exception:
            return 400, json.dumps({'success': False, 'error': 'Contact is already linked.'}), 'application/json'

        return 200, json.dumps({
            'success': True,
            'contact': {
                'id': contact.id,
                'full_name': contact.full_name,
                'email': contact.email,
            }
        }), 'application/json'

    @staticmethod
    def unlink_contact(client_id, contact_id):
        """POST /clients/{client_id}/unlink-contact/{contact_id} - Unlink (AJAX)."""
        client = Client.find(client_id)
        if not client:
            return 404, json.dumps({'success': False, 'error': 'Client not found.'}), 'application/json'

        client.unlink_contact(contact_id)

        return 200, json.dumps({'success': True}), 'application/json'
