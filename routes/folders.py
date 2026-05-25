from flask import Blueprint, request, session, jsonify
from database import execute_query
from middleware.auth import require_auth

folders_bp = Blueprint('folders', __name__)

@folders_bp.route('/', methods=['GET'])
@require_auth
def list_folders():
    """Get all folders (everyone can see, with owner info)"""
    try:
        folders = execute_query(
            '''SELECT f.*, u.username AS owner_username FROM folders f
               JOIN users u ON u.user_id = f.user_id
               ORDER BY u.username, f.folder_name''',
            fetch_all=True
        ) or []
        return jsonify(folders), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@folders_bp.route('/', methods=['POST'])
@require_auth
def create_folder():
    """Create a new folder"""
    data = request.get_json() or {}
    user_id = session.get('user_id')
    folder_name = data.get('folder_name', '').strip()
    description = data.get('description')
    
    if not folder_name:
        return jsonify({'error': 'folder_name required'}), 400
    
    try:
        execute_query(
            'INSERT INTO folders (user_id, folder_name, description) VALUES (%s, %s, %s)',
            (user_id, folder_name, description or None)
        )
        
        folder = execute_query(
            'SELECT folder_id FROM folders WHERE user_id = %s AND folder_name = %s',
            (user_id, folder_name),
            fetch_one=True
        )
        
        return jsonify({'folder_id': folder['folder_id']}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@folders_bp.route('/<int:folder_id>', methods=['DELETE'])
@require_auth
def delete_folder(folder_id):
    """Delete a folder (owner only)"""
    user_id = session.get('user_id')
    
    try:
        folder = execute_query(
            'SELECT * FROM folders WHERE folder_id = %s',
            (folder_id,),
            fetch_one=True
        )
        
        if not folder:
            return jsonify({'error': 'Not found'}), 404
        
        if folder['user_id'] != user_id:
            return jsonify({'error': 'You can only delete your own folders'}), 403
        
        execute_query(
            'DELETE FROM folders WHERE folder_id = %s',
            (folder_id,)
        )
        
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
