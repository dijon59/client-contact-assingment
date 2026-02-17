from database import get_connection


class Client:
    """Represents a client entity with auto-generated client codes."""

    def __init__(self, id=None, name=None, client_code=None):
        self.id = id
        self.name = name
        self.client_code = client_code

    @staticmethod
    def all():
        """
        Get all clients ordered by name ascending,
        with the count of linked contacts.
        """
        conn = get_connection()
        rows = conn.execute("""
            SELECT c.id, c.name, c.client_code,
                   COUNT(cc.contact_id) AS contact_count
            FROM clients c
            LEFT JOIN client_contacts cc ON c.id = cc.client_id
            GROUP BY c.id, c.name, c.client_code
            ORDER BY c.name ASC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def find(client_id):
        """Find a client by ID. Returns a Client instance or None."""
        conn = get_connection()
        row = conn.execute(
            "SELECT id, name, client_code FROM clients WHERE id = ?",
            (client_id,)
        ).fetchone()
        conn.close()

        if row:
            return Client(id=row['id'], name=row['name'], client_code=row['client_code'])
        return None

    def save(self):
        """Insert a new client or update an existing one."""
        conn = get_connection()

        if self.id is None:
            # New client - generate client code
            self.client_code = self._generate_code(conn)
            cursor = conn.execute(
                "INSERT INTO clients (name, client_code) VALUES (?, ?)",
                (self.name, self.client_code)
            )
            self.id = cursor.lastrowid
        else:
            # Existing client - update name only (code doesn't change)
            conn.execute(
                "UPDATE clients SET name = ? WHERE id = ?",
                (self.name, self.id)
            )

        conn.commit()
        conn.close()
        return self

    # Client Code Generation
    def _generate_code(self, conn):
        """
        Generate a unique client code: 3 alpha (uppercase) + 3 numeric digits.
        """
        words = self.name.upper().split()

        if len(words) > 1:
            # take first letter of each word
            alpha = ''.join(w[0] for w in words if w and w[0].isalpha())
        else:
            # take first 3 letters (alpha only)
            alpha = ''.join(c for c in words[0] if c.isalpha()) if words else ''

        # Trim to 3 characters max
        alpha = alpha[:3]

        # Pad if shorter than 3 characters
        pad_char = 0
        while len(alpha) < 3:
            alpha += chr(ord('A') + pad_char)
            pad_char += 1

        # Find next available numeric suffix
        numeric = 1
        while True:
            code = f"{alpha}{numeric:03d}"
            existing = conn.execute(
                "SELECT id FROM clients WHERE client_code = ?", (code,)
            ).fetchone()
            if not existing:
                return code
            numeric += 1

    # Contact Linking
    def get_linked_contacts(self):
        """Get all contacts linked to this client, ordered by surname, name."""
        conn = get_connection()
        rows = conn.execute("""
            SELECT ct.id, ct.name, ct.surname, ct.email
            FROM contacts ct
            INNER JOIN client_contacts cc ON ct.id = cc.contact_id
            WHERE cc.client_id = ?
            ORDER BY ct.surname ASC, ct.name ASC
        """, (self.id,)).fetchall()
        conn.close()
        return rows

    def get_available_contacts(self):
        """Get contacts NOT linked to this client."""
        conn = get_connection()
        rows = conn.execute("""
            SELECT ct.id, ct.name, ct.surname, ct.email
            FROM contacts ct
            WHERE ct.id NOT IN (
                SELECT contact_id FROM client_contacts WHERE client_id = ?
            )
            ORDER BY ct.surname ASC, ct.name ASC
        """, (self.id,)).fetchall()
        conn.close()
        return rows

    def link_contact(self, contact_id):
        """Link a contact to this client."""
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO client_contacts (client_id, contact_id) VALUES (?, ?)",
                (self.id, contact_id)
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def unlink_contact(self, contact_id):
        """Unlink a contact from this client."""
        conn = get_connection()
        conn.execute(
            "DELETE FROM client_contacts WHERE client_id = ? AND contact_id = ?",
            (self.id, contact_id)
        )
        conn.commit()
        conn.close()

    def __repr__(self):
        return f"<Client id={self.id} name='{self.name}' code='{self.client_code}'>"
