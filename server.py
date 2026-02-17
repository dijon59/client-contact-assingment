import os
import re
import mimetypes
from http.server import HTTPServer, BaseHTTPRequestHandler

from database import init_db
from controllers.client_controller import ClientController
from controllers.contact_controller import ContactController

# Server configuration
HOST = '127.0.0.1'
PORT = 8000
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')


class RequestHandler(BaseHTTPRequestHandler):
    """
    Custom HTTP request handler with URL routing.
    """

    # GET routes: (regex_pattern, handler_function)
    GET_ROUTES = [
        (r'^/$',                           '_redirect_home'),
        (r'^/clients/?$',                  '_client_list'),
        (r'^/clients/create/?$',           '_client_create_form'),
        (r'^/clients/(\d+)/edit/?$',       '_client_edit_form'),
        (r'^/contacts/?$',                 '_contact_list'),
        (r'^/contacts/create/?$',          '_contact_create_form'),
        (r'^/contacts/(\d+)/edit/?$',      '_contact_edit_form'),
    ]

    # POST routes: (regex_pattern, handler_function)
    POST_ROUTES = [
        (r'^/clients/create/?$',                             '_client_create'),
        (r'^/clients/(\d+)/edit/?$',                         '_client_update'),
        (r'^/clients/(\d+)/link-contact/?$',                 '_client_link_contact'),
        (r'^/clients/(\d+)/unlink-contact/(\d+)/?$',         '_client_unlink_contact'),
        (r'^/contacts/create/?$',                            '_contact_create'),
        (r'^/contacts/(\d+)/edit/?$',                        '_contact_update'),
        (r'^/contacts/(\d+)/link-client/?$',                 '_contact_link_client'),
        (r'^/contacts/(\d+)/unlink-client/(\d+)/?$',         '_contact_unlink_client'),
    ]

    # HTTP Method Handlers

    def do_GET(self):
        """Handle GET requests."""
        path = self.path.split('?')[0]  # Remove query string

        # Check for static files first
        if path.startswith('/static/'):
            self._serve_static(path)
            return

        # Match against GET routes
        for pattern, handler_name in self.GET_ROUTES:
            match = re.match(pattern, path)
            if match:
                handler = getattr(self, handler_name)
                handler(*match.groups())
                return

        self._send_response(404, '<h1>404 - Page Not Found</h1>', 'text/html')

    def do_POST(self):
        """Handle POST requests."""
        path = self.path.split('?')[0]

        # Read request body
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8') if content_length > 0 else ''

        # Match against POST routes
        for pattern, handler_name in self.POST_ROUTES:
            match = re.match(pattern, path)
            if match:
                handler = getattr(self, handler_name)
                handler(body, *match.groups())
                return

        self._send_response(404, '{"error": "Not found"}', 'application/json')


    # GET Route Handlers

    def _redirect_home(self):
        """Redirect root to /clients."""
        self.send_response(302)
        self.send_header('Location', '/clients')
        self.end_headers()

    def _client_list(self):
        status, html, content_type = ClientController.list_clients()
        self._send_response(status, html, content_type)

    def _client_create_form(self):
        status, html, content_type = ClientController.create_form()
        self._send_response(status, html, content_type)

    def _client_edit_form(self, client_id):
        status, html, content_type = ClientController.edit_form(int(client_id))
        self._send_response(status, html, content_type)

    def _contact_list(self):
        status, html, content_type = ContactController.list_contacts()
        self._send_response(status, html, content_type)

    def _contact_create_form(self):
        status, html, content_type = ContactController.create_form()
        self._send_response(status, html, content_type)

    def _contact_edit_form(self, contact_id):
        status, html, content_type = ContactController.edit_form(int(contact_id))
        self._send_response(status, html, content_type)

    # POST Route Handlers

    def _client_create(self, body):
        status, response, content_type = ClientController.create_client(body)
        self._send_response(status, response, content_type)

    def _client_update(self, body, client_id):
        status, response, content_type = ClientController.update_client(int(client_id), body)
        self._send_response(status, response, content_type)

    def _client_link_contact(self, body, client_id):
        status, response, content_type = ClientController.link_contact(int(client_id), body)
        self._send_response(status, response, content_type)

    def _client_unlink_contact(self, body, client_id, contact_id):
        status, response, content_type = ClientController.unlink_contact(int(client_id), int(contact_id))
        self._send_response(status, response, content_type)

    def _contact_create(self, body):
        status, response, content_type = ContactController.create_contact(body)
        self._send_response(status, response, content_type)

    def _contact_update(self, body, contact_id):
        status, response, content_type = ContactController.update_contact(int(contact_id), body)
        self._send_response(status, response, content_type)

    def _contact_link_client(self, body, contact_id):
        status, response, content_type = ContactController.link_client(int(contact_id), body)
        self._send_response(status, response, content_type)

    def _contact_unlink_client(self, body, contact_id, client_id):
        status, response, content_type = ContactController.unlink_client(int(contact_id), int(client_id))
        self._send_response(status, response, content_type)


    # Static File Serving

    def _serve_static(self, path):
        """Serve static files (CSS, JS, images)."""
        # Remove /static/ prefix and sanitize path
        relative_path = path[8:]  # Remove '/static/'
        file_path = os.path.join(STATIC_DIR, relative_path)
        file_path = os.path.realpath(file_path)

        # we ensure the path is within STATIC_DIR
        if not file_path.startswith(os.path.realpath(STATIC_DIR)):
            self._send_response(403, 'Forbidden', 'text/plain')
            return

        if os.path.isfile(file_path):
            content_type, _ = mimetypes.guess_type(file_path)
            if content_type is None:
                content_type = 'application/octet-stream'

            with open(file_path, 'rb') as f:
                content = f.read()

            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        else:
            self._send_response(404, 'File not found', 'text/plain')

    # Response Helpers

    def _send_response(self, status_code, body, content_type):
        """Send an HTTP response."""
        self.send_response(status_code)
        self.send_header('Content-Type', f'{content_type}; charset=utf-8')
        encoded = body.encode('utf-8')
        self.send_header('Content-Length', str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):
        """Override to provide cleaner logging."""
        print(f"[{self.log_date_time_string()}] {args[0]}")


# Server Entry Point

def run_server():
    """Initialize database and start the HTTP server."""
    init_db()
    server = HTTPServer((HOST, PORT), RequestHandler)
    print(f"{'=' * 50}")
    print(f"  Client Contact Systerm")
    print(f"  Server running at http://{HOST}:{PORT}")
    print(f"  Press Ctrl+C to stop")
    print(f"{'=' * 50}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == '__main__':
    run_server()
