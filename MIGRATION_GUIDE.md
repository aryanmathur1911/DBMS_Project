# Migration Guide: Node.js/Express + SQLite → Python/Flask + MySQL

This guide helps you migrate from the original Node.js version to the new Flask + MySQL version.

## What Changed

### Technology Stack
| Component | Original | New |
|-----------|----------|-----|
| Runtime | Node.js | Python 3.8+ |
| Framework | Express | Flask |
| Database | SQLite | MySQL |
| Auth | express-session + bcryptjs | Flask-Session + werkzeug |
| Password Hashing | bcryptjs | werkzeug.security |

### What Stayed the Same
✅ All API endpoints and contracts
✅ Frontend code (HTML, CSS, JavaScript)
✅ Database schema structure
✅ All features and functionality
✅ User experience

## Quick Start (New Installation)

If you're starting fresh with no existing data:

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure MySQL:**
   Edit `.env` with your MySQL credentials:
   ```env
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=notesapp
   ```

3. **Run setup script:**
   ```bash
   python setup.py
   ```

4. **Start the application:**
   ```bash
   python app.py
   ```

Visit `http://localhost:3000`

## Migrating Existing Data

If you have data in the original SQLite database:

### Option 1: Using MySQL Data Import Tool

1. **Export SQLite data to CSV:**
   ```bash
   # Export each table from your notes.db
   sqlite3 notes.db ".mode csv" ".headers on" \
     "SELECT * FROM users;" > users.csv
   sqlite3 notes.db ".mode csv" ".headers on" \
     "SELECT * FROM folders;" > folders.csv
   sqlite3 notes.db ".mode csv" ".headers on" \
     "SELECT * FROM notes;" > notes.csv
   sqlite3 notes.db ".mode csv" ".headers on" \
     "SELECT * FROM tags;" > tags.csv
   sqlite3 notes.db ".mode csv" ".headers on" \
     "SELECT * FROM note_tags;" > note_tags.csv
   sqlite3 notes.db ".mode csv" ".headers on" \
     "SELECT * FROM comments;" > comments.csv
   ```

2. **Create migration script:**
   Create `migrate_data.py`:
   ```python
   import csv
   import mysql.connector
   from datetime import datetime
   from dotenv import load_dotenv
   import os

   load_dotenv()

   conn = mysql.connector.connect(
       host=os.getenv('DB_HOST'),
       user=os.getenv('DB_USER'),
       password=os.getenv('DB_PASSWORD'),
       database=os.getenv('DB_NAME')
   )
   cursor = conn.cursor()

   # Users - Need to map password hashes
   print("Importing users...")
   with open('users.csv', 'r') as f:
       reader = csv.DictReader(f)
       for row in reader:
           cursor.execute(
               '''INSERT INTO users (user_id, username, email, password, created_at)
                  VALUES (%s, %s, %s, %s, %s)''',
               (row['user_id'], row['username'], row['email'], 
                row['password'], row['created_at'])
           )
   conn.commit()

   # Similar imports for folders, notes, tags, etc.
   # ...

   conn.close()
   print("Migration complete!")
   ```

3. **Run migration:**
   ```bash
   python migrate_data.py
   ```

### Option 2: Manual SQL Insert

1. **Set up Flask application:**
   ```bash
   python setup.py
   python app.py
   ```

2. **In MySQL client:**
   ```bash
   mysql -u root -p notesapp
   ```

3. **Insert data using SQL:**
   ```sql
   -- Disable foreign key checks temporarily
   SET FOREIGN_KEY_CHECKS = 0;

   -- Insert users (from your CSV or source)
   INSERT INTO users (user_id, username, email, password, created_at) VALUES
   (1, 'john_doe', 'john@example.com', 'hashed_password_here', '2024-01-01 10:00:00'),
   ...;

   -- Insert folders, notes, tags, comments...

   -- Re-enable foreign key checks
   SET FOREIGN_KEY_CHECKS = 1;
   ```

**Note:** Passwords are hashed differently between bcryptjs and werkzeug. If you need to preserve user passwords, you may need to require users to reset passwords on first login after migration.

### Option 3: Keep Both Systems Running (Parallel Migration)

Run the Flask app alongside the original Node.js app during transition:

1. **Start Node.js on original port:**
   ```bash
   npm start  # runs on 3000
   ```

2. **Start Flask on different port:**
   ```bash
   PORT=3001 python app.py
   ```

3. **Gradually migrate users:**
   - Allow new users to register on Flask version
   - Export data from Node version as needed
   - Test thoroughly before cutover

## Verification Checklist

After migration, verify:

- [ ] MySQL database is created and populated
- [ ] Flask application starts without errors
- [ ] Frontend loads at `http://localhost:3000`
- [ ] Can register new users
- [ ] Can login with existing users
- [ ] Can create/edit/delete notes
- [ ] Tags and folders work correctly
- [ ] Comments system works
- [ ] User profiles display correctly
- [ ] Session persistence works

## Troubleshooting

### "Access denied for user 'root'@'localhost'"
- Check MySQL user and password in `.env`
- Verify MySQL is running
- Check user permissions

### "No module named 'mysql.connector'"
- Run: `pip install mysql-connector-python`
- Ensure requirements.txt is installed

### "Database already exists" warning
- This is normal on subsequent runs - the app checks if DB exists before creating

### Users can't login after migration
- Password hashes may be incompatible between systems
- Users should use "forgot password" or reset password
- Or manually rehash passwords before migration

### Port 3000 already in use
- Find what's using it: `lsof -i :3000`
- Kill the process or use different port: `PORT=3001 python app.py`

## Rollback Plan

If you need to rollback to the original system:

1. **Backup MySQL data:**
   ```bash
   mysqldump -u root -p notesapp > backup.sql
   ```

2. **Stop Flask app:** `Ctrl+C`

3. **Start original Node app:**
   ```bash
   npm start
   ```

The original SQLite database file (`notes.db`) remains unchanged.

## Performance Considerations

- **MySQL is more robust** for concurrent users
- **Better scalability** for large note collections
- **Native transaction support** for data integrity
- **Better query optimization** with indexes

## Support

For issues specific to this migration:

1. Check FLASK_README.md for setup issues
2. Review database.py for connection issues
3. Check route files for API behavior differences
4. Verify .env configuration
5. Check Flask debug output for error details

## Next Steps

1. Back up original SQLite database
2. Install Python and MySQL if not already installed
3. Run `python setup.py` for guided setup
4. Test all features thoroughly
5. Migrate data as needed
6. Verify everything works
7. Deploy with confidence!
