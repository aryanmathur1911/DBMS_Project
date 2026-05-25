from flask import Flask, session, request, jsonify
from flask_session import Session
from flask_cors import CORS
import os
from datetime import timedelta
from dotenv import load_dotenv
from database import init_db

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'change-me-please')
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

Session(app)

# Initialize database
init_db()

# Register blueprints
from routes import auth_bp, notes_bp, tags_bp, folders_bp, users_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(notes_bp, url_prefix='/api/notes')
app.register_blueprint(tags_bp, url_prefix='/api/tags')
app.register_blueprint(folders_bp, url_prefix='/api/folders')
app.register_blueprint(users_bp, url_prefix='/api/users')

# Serve static files
from flask import send_from_directory

@app.route('/')
def index():
    return send_from_directory('public', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('public', filename)

@app.errorhandler(404)
def not_found(e):
    # Serve index.html for any route not matching /api
    if request.path.startswith('/api'):
        return jsonify({'error': 'Not found'}), 404
    return send_from_directory('public', 'index.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=3000)
