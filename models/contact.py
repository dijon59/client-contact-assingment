import re
from database import get_connection


class Contact:
    """Represents a contact entity."""

    def __init__(self, id=None, name=None, surname=None, email=None):
        self.id = id
        self.name = name
        self.surname = surname
        self.email = email

    # Properties

    @property
    def full_name(self):
        """Return full name in {Surname} {Name} format."""
        return f"{self.surname} {self.name}"


    @staticmethod
    def all():
        """
        Get all contacts ordered by full name (surname, name) ascending,
        with the count of linked clients.
        """
        conn = get_connection()
        rows = conn.execute("""
            SELECT ct.id, ct.name, ct.surname, ct.email,
                   COUNT(cc.client_id) AS client_count
            FROM contacts ct
            LEFT JOIN client_contacts cc ON ct.id = cc.contact_id
            GROUP BY ct.id, ct.name, ct.surname, ct.email
            ORDER BY ct.surname ASC, ct.name ASC
        """).fetchall()
        conn.close()
        return rows

    @staticmethod
    def find(contact_id):
        """Find a contact by ID. Returns a Contact instance or None."""
        conn = get_connection()
        row = conn.execute(
            "SELECT id, name, surname, email FROM contacts WHERE id = ?",
            (contact_id,)
        ).fetchone()
        conn.close()

        if row:
            return Contact(
                id=row['id'],
                name=row['name'],
                surname=row['surname'],
                email=row['email']
            )
        return None

    @staticmethod
    def email_exists(email, exclude_id=None):
        """Check if an email already exists in the database."""
        conn = get_connection()
        if exclude_id:
            row = conn.execute(
                "SELECT id FROM contacts WHERE email = ? AND id != ?",
                (email, exclude_id)
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT id FROM contacts WHERE email = ?",
                (email,)
            ).fetchone()
        conn.close()
        return row is not None

    @staticmethod
    def is_valid_email(email):
        """Validate email format using regex."""
        pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
        return bool(re.match(pattern, email))

    def save(self):
        """Insert a new contact or update an existing one."""
        conn = get_connection()

        if self.id is None:
            cursor = conn.execute(
                "INSERT INTO contacts (name, surname, email) VALUES (?, ?, ?)",
                (self.name, self.surname, self.email)
            )
            self.id = cursor.lastrowid
        else:
            conn.execute(
                "UPDATE contacts SET name = ?, surname = ?, email = ? WHERE id = ?",
                (self.name, self.surname, self.email, self.id)
            )

        conn.commit()
        conn.close()
        return self

    def get_linked_clients(self):
        """Get all clients linked to this contact, ordered by name."""
        conn = get_connection()
        rows = conn.execute("""
            SELECT c.id, c.name, c.client_code
            FROM clients c
            INNER JOIN client_contacts cc ON c.id = cc.client_id
            WHERE cc.contact_id = ?
            ORDER BY c.name ASC
        """, (self.id,)).fetchall()
        conn.close()
        return rows

    def get_available_clients(self):
        """Get clients NOT linked to this contact."""
        conn = get_connection()
        rows = conn.execute("""
            SELECT c.id, c.name, c.client_code
            FROM clients c
            WHERE c.id NOT IN (
                SELECT client_id FROM client_contacts WHERE contact_id = ?
            )
            ORDER BY c.name ASC
        """, (self.id,)).fetchall()
        conn.close()
        return rows

    def link_client(self, client_id):
        """Link a client to this contact."""
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO client_contacts (client_id, contact_id) VALUES (?, ?)",
                (client_id, self.id)
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def unlink_client(self, client_id):
        """Unlink a client from this contact."""
        conn = get_connection()
        conn.execute(
            "DELETE FROM client_contacts WHERE client_id = ? AND contact_id = ?",
            (client_id, self.id)
        )
        conn.commit()
        conn.close()

    def __repr__(self):
        return f"<Contact id={self.id} name='{self.full_name}' email='{self.email}'>"
