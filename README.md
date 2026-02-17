# Client Contact Manager

A web application for managing clients and contacts, built with **pure Python** (no frameworks) and **SQLite** as database. 


## Features

- **Clients**: Create, edit, and list clients with auto-generated client codes
- **Contacts**: Create, edit, and list contacts with email validation
- **Many-to-Many Linking**: Link/unlink contacts to clients and vice versa via AJAX
- **Client Code Generation**: Automatic 6-character alphanumeric codes
- **Tabbed Forms**: General info and linked records on separate tabs
- **JavaScript Validation**: Client-side form validation before submission
- **AJAX Operations**: All save, link, and unlink operations use AJAX

## Tech Stack

- **Backend**: Python 3 (`http.server` — no frameworks)
- **Database**: SQLite3 (built-in, with proper indexing)
- **Frontend**: HTML, CSS, JavaScript (vanilla)
- **Architecture**: MVC (Model-View-Controller) with OOP (class-based)

## Setup & Run

### Prerequisites
- Python 3.8+ (no pip packages required — everything is built-in)

### Running the Application

```bash
python server.py
```

That's it. Open **http://127.0.0.1:8000/** in your browser.

The SQLite database (`app.db`) is created automatically on first run.
