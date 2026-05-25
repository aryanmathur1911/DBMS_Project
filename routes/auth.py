from flask import Blueprint, request, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import execute_query
import mysql.connector

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not username or not email or not password:
        return jsonify({'error': 'username, email, password required'}), 400
    
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    try:
        hash_password = generate_password_hash(password)
        
        result = execute_query(
            'INSERT INTO users (username, email, password) VALUES (%s, %s, %s)',
            (username, email, hash_password)
        )
        
        # Get the inserted user ID
        user = execute_query(
            'SELECT user_id, username, email FROM users WHERE username = %s',
            (username,),
            fetch_one=True
        )
        
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        
        return jsonify({
            'user_id': user['user_id'],
            'username': user['username'],
            'email': user['email']
        }), 200
    
    except mysql.connector.Error as e:
        if 'Duplicate' in str(e):
            return jsonify({'error': 'Username or email already taken'}), 400
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username', '')
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'error': 'username and password required'}), 400
    
    try:
        user = execute_query(
            'SELECT * FROM users WHERE username = %s OR email = %s',
            (username, username),
            fetch_one=True
        )
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not check_password_hash(user['password'], password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        
        return jsonify({
            'user_id': user['user_id'],
            'username': user['username'],
            'email': user['email']
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'ok': True}), 200

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    user_id = session.get('user_id')
    
    if not user_id:
        return jsonify({'user': None}), 200
    
    try:
        user = execute_query(
            'SELECT user_id, username, email FROM users WHERE user_id = %s',
            (user_id,),
            fetch_one=True
        )
        return jsonify({'user': user}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
