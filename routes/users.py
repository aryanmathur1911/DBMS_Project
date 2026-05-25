from flask import Blueprint, session, jsonify
from database import execute_query
from middleware.auth import require_auth

users_bp = Blueprint('users', __name__)

@users_bp.route('/', methods=['GET'])
@require_auth
def list_users():
    """Get all users with their data"""
    try:
        users = execute_query(
            'SELECT user_id, username, email, created_at FROM users ORDER BY username',
            fetch_all=True
        ) or []
        
        data = []
        for user in users:
            folders = execute_query(
                'SELECT folder_id, folder_name FROM folders WHERE user_id = %s ORDER BY folder_name',
                (user['user_id'],),
                fetch_all=True
            ) or []
            
            tags = execute_query(
                'SELECT tag_id, tag_name FROM tags WHERE user_id = %s ORDER BY tag_name',
                (user['user_id'],),
                fetch_all=True
            ) or []
            
            notes = execute_query(
                '''SELECT note_id, title, folder_id, created_at, updated_at 
                   FROM notes WHERE user_id = %s ORDER BY updated_at DESC''',
                (user['user_id'],),
                fetch_all=True
            ) or []
            
            data.append({
                **user,
                'folder_count': len(folders),
                'tag_count': len(tags),
                'note_count': len(notes),
                'folders': folders,
                'tags': tags,
                'notes': notes
            })
        
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
