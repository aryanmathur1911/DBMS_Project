# Notes App - Flask + MySQL

This is the migrated version of the Notes app from Node.js/Express + SQLite to Python Flask + MySQL.

## Prerequisites

- Python 3.8+
- MySQL Server 5.7+
- pip (Python package manager)

## Installation & Setup

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Database

Edit `.env` file with your MySQL credentials:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=notesapp
SECRET_KEY=your-secret-key-here
```

### 3. Initialize Database

The database will be automatically initialized when you start the Flask application for the first time. The tables will be created automatically.

If you need to manually initialize:

```bash
python -c "from database import init_db; init_db()"
```

### 4. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:3000`

## Project Structure

```
├── app.py                 # Main Flask application
├── database.py           # Database connection and initialization
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
├── middleware/
│   ├── __init__.py
│   └── auth.py          # Authentication middleware
├── routes/
│   ├── __init__.py
│   ├── auth.py          # Authentication routes
│   ├── notes.py         # Notes CRUD routes
│   ├── tags.py          # Tags CRUD routes
│   ├── folders.py       # Folders CRUD routes
│   └── users.py         # Users listing routes
└── public/              # Frontend files (unchanged)
    ├── index.html
    ├── app.js
    └── styles.css
```

## API Endpoints

All endpoints are identical to the original Express app:

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/me` - Get current user

### Notes
- `GET /api/notes` - List all notes
- `GET /api/notes/mine` - Get current user's notes
- `GET /api/notes/:id` - Get single note
- `POST /api/notes` - Create note
- `PUT /api/notes/:id` - Update note
- `DELETE /api/notes/:id` - Delete note
- `POST /api/notes/:id/comments` - Add comment
- `DELETE /api/notes/:id/comments/:cid` - Delete comment

### Tags
- `GET /api/tags` - List all tags
- `POST /api/tags` - Create tag
- `PUT /api/tags/:id` - Update tag
- `DELETE /api/tags/:id` - Delete tag

### Folders
- `GET /api/folders` - List all folders
- `POST /api/folders` - Create folder
- `DELETE /api/folders/:id` - Delete folder

### Users
- `GET /api/users` - List all users with their data

## Frontend

The frontend remains completely unchanged from the original version. All JavaScript API calls are compatible with the new Flask backend.

## Features Preserved

✅ User registration and authentication with bcryptjs password hashing
✅ Notes CRUD operations (Create, Read, Update, Delete)
✅ Folders for organizing notes
✅ Tags system with many-to-many relationships
✅ Comments on notes
✅ User profiles and public viewing
✅ Session-based authentication
✅ Same UI/UX experience

## Differences from Original

- Database: SQLite → MySQL
- Backend: Express.js → Flask
- Password hashing: bcryptjs → Werkzeug
- Session management: express-session → Flask-Session
- All business logic and API contracts remain identical

## Troubleshooting

### MySQL Connection Error
- Ensure MySQL service is running
- Check database credentials in `.env`
- Verify MySQL user has necessary permissions

### Database Not Initializing
- Check MySQL user permissions
- Ensure the database user can create databases
- Check error logs in the console

### Port Already in Use
By default, the app runs on port 3000. To use a different port:

```bash
PORT=5000 python app.py
```

Or modify the port in `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

## Development

For development with auto-reload:

```bash
FLASK_ENV=development python app.py
```

The Flask development server will automatically reload when files change.
