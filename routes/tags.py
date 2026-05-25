from flask import Blueprint, request, session, jsonify
from database import execute_query
from middleware.auth import require_auth
import mysql.connector

tags_bp = Blueprint('tags', __name__)

@tags_bp.route('/', methods=['GET'])
@require_auth
def list_tags():
    """Get all tags (everyone can see, with owner info)"""
    try:
        tags = execute_query(
            '''SELECT t.*, u.username AS owner_username FROM tags t
               JOIN users u ON u.user_id = t.user_id
               ORDER BY u.username, t.tag_name''',
            fetch_all=True
        ) or []
        return jsonify(tags), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tags_bp.route('/', methods=['POST'])
@require_auth
def create_tag():
    """Create a new tag"""
    data = request.get_json() or {}
    user_id = session.get('user_id')
    tag_name = data.get('tag_name', '').strip()
    description = data.get('description')
    
    if not tag_name:
        return jsonify({'error': 'tag_name required'}), 400
    
    try:
        execute_query(
            'INSERT INTO tags (user_id, tag_name, description) VALUES (%s, %s, %s)',
            (user_id, tag_name, description or None)
        )
        
        tag = execute_query(
            'SELECT tag_id FROM tags WHERE user_id = %s AND tag_name = %s',
            (user_id, tag_name),
            fetch_one=True
        )
        
        return jsonify({'tag_id': tag['tag_id']}), 200
    except mysql.connector.Error as e:
        if 'Duplicate' in str(e):
            return jsonify({'error': 'Tag already exists'}), 400
        return jsonify({'error': str(e)}), 500

@tags_bp.route('/<int:tag_id>', methods=['PUT'])
@require_auth
def update_tag(tag_id):
    """Update a tag (owner only)"""
    data = request.get_json() or {}
    user_id = session.get('user_id')
    
    try:
        tag = execute_query(
            'SELECT * FROM tags WHERE tag_id = %s',
            (tag_id,),
            fetch_one=True
        )
        
        if not tag:
            return jsonify({'error': 'Not found'}), 404
        
        if tag['user_id'] != user_id:
            return jsonify({'error': 'You can only edit your own tags'}), 403
        
        tag_name = data.get('tag_name', tag['tag_name'])
        description = data.get('description', tag['description'])
        
        execute_query(
            'UPDATE tags SET tag_name = %s, description = %s WHERE tag_id = %s',
            (tag_name, description, tag_id)
        )
        
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tags_bp.route('/<int:tag_id>', methods=['DELETE'])
@require_auth
def delete_tag(tag_id):
    """Delete a tag (owner only)"""
    user_id = session.get('user_id')
    
    try:
        tag = execute_query(
            'SELECT * FROM tags WHERE tag_id = %s',
            (tag_id,),
            fetch_one=True
        )
        
        if not tag:
            return jsonify({'error': 'Not found'}), 404
        
        if tag['user_id'] != user_id:
            return jsonify({'error': 'You can only delete your own tags'}), 403
        
        execute_query(
            'DELETE FROM tags WHERE tag_id = %s',
            (tag_id,)
        )
        
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
