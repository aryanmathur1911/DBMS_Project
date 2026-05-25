from flask import Blueprint, request, session, jsonify
from database import execute_query, get_connection
from middleware.auth import require_auth
import mysql.connector

notes_bp = Blueprint('notes', __name__)

def enrich_note(note):
    """Attach tags, author, comment count, and folder info to a note"""
    author = execute_query(
        'SELECT username FROM users WHERE user_id = %s',
        (note['user_id'],),
        fetch_one=True
    )
    
    tags = execute_query(
        '''SELECT t.tag_id, t.tag_name FROM tags t
           JOIN note_tags nt ON nt.tag_id = t.tag_id
           WHERE nt.note_id = %s''',
        (note['note_id'],),
        fetch_all=True
    ) or []
    
    comment_count = execute_query(
        'SELECT COUNT(*) AS c FROM comments WHERE note_id = %s',
        (note['note_id'],),
        fetch_one=True
    )
    
    folder = None
    if note.get('folder_id'):
        folder = execute_query(
            'SELECT folder_id, folder_name FROM folders WHERE folder_id = %s',
            (note['folder_id'],),
            fetch_one=True
        )
    
    return {
        **note,
        'author': author['username'] if author else 'unknown',
        'tags': tags,
        'folder': folder,
        'comment_count': comment_count['c'] if comment_count else 0
    }

@notes_bp.route('/', methods=['GET'])
def list_notes():
    """List all notes with optional filters"""
    folder_id = request.args.get('folder_id')
    user_id = request.args.get('user_id')
    
    conditions = []
    params = []
    
    if user_id:
        conditions.append('user_id = %s')
        params.append(user_id)
    
    if folder_id:
        conditions.append('folder_id = %s')
        params.append(folder_id)
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    query = f'SELECT * FROM notes{where_clause} ORDER BY updated_at DESC'
    
    try:
        notes = execute_query(query, params, fetch_all=True) or []
        return jsonify([enrich_note(n) for n in notes]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/mine', methods=['GET'])
@require_auth
def get_my_notes():
    """Get current user's notes"""
    user_id = session.get('user_id')
    folder_id = request.args.get('folder_id')
    
    try:
        if folder_id:
            notes = execute_query(
                '''SELECT * FROM notes WHERE user_id = %s AND folder_id = %s 
                   ORDER BY updated_at DESC''',
                (user_id, folder_id),
                fetch_all=True
            ) or []
        else:
            notes = execute_query(
                'SELECT * FROM notes WHERE user_id = %s ORDER BY updated_at DESC',
                (user_id,),
                fetch_all=True
            ) or []
        
        return jsonify([enrich_note(n) for n in notes]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>', methods=['GET'])
def get_note(note_id):
    """Get a single note with comments"""
    try:
        note = execute_query(
            'SELECT * FROM notes WHERE note_id = %s',
            (note_id,),
            fetch_one=True
        )
        
        if not note:
            return jsonify({'error': 'Not found'}), 404
        
        comments = execute_query(
            '''SELECT c.*, u.username FROM comments c
               JOIN users u ON u.user_id = c.user_id
               WHERE note_id = %s ORDER BY c.created_at ASC''',
            (note_id,),
            fetch_all=True
        ) or []
        
        enriched = enrich_note(note)
        enriched['comments'] = comments
        
        return jsonify(enriched), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/', methods=['POST'])
@require_auth
def create_note():
    """Create a new note"""
    data = request.get_json() or {}
    user_id = session.get('user_id')
    title = data.get('title', '').strip()
    content = data.get('content', '')
    folder_id = data.get('folder_id')
    tag_ids = data.get('tag_ids', [])
    
    if not title:
        return jsonify({'error': 'title required'}), 400
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'INSERT INTO notes (user_id, folder_id, title, content) VALUES (%s, %s, %s, %s)',
            (user_id, folder_id or None, title, content)
        )
        conn.commit()
        
        note_id = cursor.lastrowid
        
        if tag_ids:
            for tag_id in tag_ids:
                # Verify tag belongs to user
                tag = execute_query(
                    'SELECT tag_id FROM tags WHERE tag_id = %s AND user_id = %s',
                    (tag_id, user_id),
                    fetch_one=True
                )
                if tag:
                    cursor.execute(
                        'INSERT IGNORE INTO note_tags (note_id, tag_id) VALUES (%s, %s)',
                        (note_id, tag_id)
                    )
                    conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({'note_id': note_id}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>', methods=['PUT'])
@require_auth
def update_note(note_id):
    """Update a note (owner only)"""
    data = request.get_json() or {}
    user_id = session.get('user_id')
    
    try:
        note = execute_query(
            'SELECT * FROM notes WHERE note_id = %s',
            (note_id,),
            fetch_one=True
        )
        
        if not note:
            return jsonify({'error': 'Not found'}), 404
        
        if note['user_id'] != user_id:
            return jsonify({'error': 'You can only edit your own notes'}), 403
        
        title = data.get('title', note['title'])
        content = data.get('content', note['content'])
        folder_id = data.get('folder_id', note['folder_id']) if 'folder_id' in data else note['folder_id']
        tag_ids = data.get('tag_ids')
        
        execute_query(
            '''UPDATE notes SET title = %s, content = %s, folder_id = %s, 
               updated_at = CURRENT_TIMESTAMP WHERE note_id = %s''',
            (title, content, folder_id, note_id)
        )
        
        if tag_ids is not None:
            execute_query(
                'DELETE FROM note_tags WHERE note_id = %s',
                (note_id,)
            )
            
            for tag_id in tag_ids:
                tag = execute_query(
                    'SELECT tag_id FROM tags WHERE tag_id = %s AND user_id = %s',
                    (tag_id, user_id),
                    fetch_one=True
                )
                if tag:
                    execute_query(
                        'INSERT IGNORE INTO note_tags (note_id, tag_id) VALUES (%s, %s)',
                        (note_id, tag_id)
                    )
        
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>', methods=['DELETE'])
@require_auth
def delete_note(note_id):
    """Delete a note (owner only)"""
    user_id = session.get('user_id')
    
    try:
        note = execute_query(
            'SELECT * FROM notes WHERE note_id = %s',
            (note_id,),
            fetch_one=True
        )
        
        if not note:
            return jsonify({'error': 'Not found'}), 404
        
        if note['user_id'] != user_id:
            return jsonify({'error': 'You can only delete your own notes'}), 403
        
        execute_query(
            'DELETE FROM notes WHERE note_id = %s',
            (note_id,)
        )
        
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>/comments', methods=['POST'])
@require_auth
def add_comment(note_id):
    """Add a comment to a note"""
    data = request.get_json() or {}
    user_id = session.get('user_id')
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({'error': 'text required'}), 400
    
    try:
        note = execute_query(
            'SELECT note_id FROM notes WHERE note_id = %s',
            (note_id,),
            fetch_one=True
        )
        
        if not note:
            return jsonify({'error': 'Note not found'}), 404
        
        execute_query(
            'INSERT INTO comments (note_id, user_id, comment_text) VALUES (%s, %s, %s)',
            (note_id, user_id, text)
        )
        
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>/comments/<int:comment_id>', methods=['DELETE'])
@require_auth
def delete_comment(note_id, comment_id):
    """Delete own comment"""
    user_id = session.get('user_id')
    
    try:
        comment = execute_query(
            'SELECT * FROM comments WHERE comment_id = %s',
            (comment_id,),
            fetch_one=True
        )
        
        if not comment:
            return jsonify({'error': 'Not found'}), 404
        
        if comment['user_id'] != user_id:
            return jsonify({'error': 'Not your comment'}), 403
        
        execute_query(
            'DELETE FROM comments WHERE comment_id = %s',
            (comment_id,)
        )
        
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
