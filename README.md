# Notes App — Full Stack (Flask + MySQL)

Multi-user note-taking application. Migrated from Node.js/Express + SQLite to **Python/Flask + MySQL** for improved scalability and production-readiness.

## Requirements
- **Python 3.8+**
- **MySQL 5.7+**
- **pip** (Python package manager)

## Features
- Register / login with werkzeug-hashed passwords
- Each user can create/edit/delete **only their own** notes & tags
- Any logged-in user can **view** all notes and **comment** on them
- Tags, folders, comments — all per the ER diagram
- Vanilla HTML + CSS frontend, Flask backend
- Session-based authentication
- Responsive UI with Tailwind CSS

## Install & Run

```bash
# Install Python dependencies
pip install -r requirements.txt

# Configure database credentials in .env
# Edit DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

# Run automated setup (first time only)
python setup.py

# Start the application
python app.py
```

Then open http://localhost:3000

The database is created and initialized automatically on first launch.

## Schema (matches ER diagram)
- **users** (user_id, username, email, password, created_at)
- **folders** (folder_id, user_id fk, folder_name, description, created_at)
- **notes** (note_id, user_id fk, folder_id fk, title, content, created_at, updated_at)
- **tags** (tag_id, user_id fk, tag_name, description, created_at)
- **note_tags** (note_id fk, tag_id fk) — M:N relationship
- **comments** (comment_id, note_id fk, user_id fk, comment_text, created_at)

## Tech Stack
- Backend: Python 3.8+ + Flask 2.3.3 + Flask-Session
- Database: MySQL 5.7+ via mysql-connector-python
- Authentication: werkzeug.security for password hashing
- Frontend: plain HTML + vanilla CSS + small vanilla JS (fetch)

## Project Structure
```
Notesapp_backup/
├── app.py                 # Main Flask application
├── database.py           # MySQL connection & initialization
├── requirements.txt      # Python dependencies
├── .env                  # Database configuration
├── setup.py             # Automated setup script
├── middleware/          # Authentication middleware
├── routes/              # API endpoints (auth, notes, tags, folders, users)
└── public/              # Frontend (HTML, CSS, JS)
```

## Documentation
- **QUICKSTART.md** — Quick setup guide (5 minutes)
- **FLASK_README.md** — Complete documentation
- **MIGRATION_GUIDE.md** — How to migrate existing data
- **FILE_INDEX.md** — Detailed file reference

## API Endpoints
All endpoints are compatible with the original Express version:
- `POST /api/auth/register` — Register new user
- `POST /api/auth/login` — Login user
- `GET /api/auth/me` — Get current user
- `POST /api/notes` — Create note
- `GET /api/notes` — List notes
- `GET /api/notes/mine` — Get current user's notes
- `PUT /api/notes/:id` — Update note
- `DELETE /api/notes/:id` — Delete note
- `POST /api/notes/:id/comments` — Add comment
- And more... (see FLASK_README.md for full list)

## Troubleshooting

**MySQL Connection Error**
- Ensure MySQL is running
- Check credentials in `.env`
- Verify user has database privileges

**Missing Python Modules**
```bash
pip install -r requirements.txt
```

**Port 3000 Already in Use**
```bash
PORT=3001 python app.py
```

**Database Issues**
```bash
python -c "from database import init_db; init_db()"
```

For more help, see **FLASK_README.md** troubleshooting section.
