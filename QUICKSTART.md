# Quick Start Guide

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Edit `.env` with your MySQL connection details:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=notesapp
```

### 3. Run Setup Script (Recommended)
```bash
python setup.py
```
This will:
- Check Python version
- Check MySQL installation
- Install dependencies
- Initialize database

### 4. Start Application
```bash
python app.py
```

Access the app at **http://localhost:3000**

## Project Structure

```
Notesapp_backup/
├── app.py                    # Main Flask app
├── database.py              # MySQL setup
├── requirements.txt         # Dependencies
├── .env                     # Configuration
├── setup.py                 # Setup script
├── FLASK_README.md          # Full documentation
├── MIGRATION_GUIDE.md       # Data migration help
├── flask_session/           # Session storage
├── middleware/
│   ├── __init__.py
│   └── auth.py             # Auth decorator
├── routes/
│   ├── __init__.py
│   ├── auth.py             # /api/auth
│   ├── notes.py            # /api/notes
│   ├── tags.py             # /api/tags
│   ├── folders.py          # /api/folders
│   └── users.py            # /api/users
└── public/                 # Frontend (unchanged)
    ├── index.html
    ├── app.js
    └── styles.css
```

## API Endpoints (Same as Original)

### Auth
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout
- `GET /api/auth/me` - Current user

### Notes
- `GET /api/notes` - List notes
- `GET /api/notes/mine` - My notes
- `GET /api/notes/:id` - Get note
- `POST /api/notes` - Create
- `PUT /api/notes/:id` - Update
- `DELETE /api/notes/:id` - Delete
- `POST /api/notes/:id/comments` - Add comment
- `DELETE /api/notes/:id/comments/:cid` - Delete comment

### Tags
- `GET /api/tags` - List
- `POST /api/tags` - Create
- `PUT /api/tags/:id` - Update
- `DELETE /api/tags/:id` - Delete

### Folders
- `GET /api/folders` - List
- `POST /api/folders` - Create
- `DELETE /api/folders/:id` - Delete

### Users
- `GET /api/users` - List all users

## Features

✅ User registration & login
✅ Create, edit, delete notes
✅ Organize notes with folders & tags
✅ Comments on notes
✅ User profiles
✅ Responsive UI (unchanged)
✅ Session management
✅ Password hashing

## Troubleshooting

### "ModuleNotFoundError: No module named 'mysql.connector'"
```bash
pip install mysql-connector-python
```

### "Can't connect to MySQL server"
- Check MySQL is running
- Verify credentials in `.env`
- Check DB user permissions

### Port 3000 already in use
```bash
PORT=3001 python app.py
```

## Differences from Original

The backend changed but **the API and UI remain 100% compatible**.

- Database: SQLite → **MySQL**
- Runtime: Node.js → **Python**
- Framework: Express → **Flask**
- Password auth: bcryptjs → **werkzeug.security**

## Next Steps

1. ✅ Install dependencies: `pip install -r requirements.txt`
2. ✅ Configure MySQL in `.env`
3. ✅ Run setup: `python setup.py`
4. ✅ Start app: `python app.py`
5. ✅ Access at http://localhost:3000
6. 📖 See FLASK_README.md for full documentation
7. 🔄 See MIGRATION_GUIDE.md for data migration

## Support

- **FLASK_README.md** - Complete setup & API documentation
- **MIGRATION_GUIDE.md** - Migrating data from SQLite
- **setup.py** - Automated setup script

Enjoy your new Flask + MySQL Notes App! 🚀
