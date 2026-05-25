from .auth import auth_bp
from .notes import notes_bp
from .tags import tags_bp
from .folders import folders_bp
from .users import users_bp

__all__ = ['auth_bp', 'notes_bp', 'tags_bp', 'folders_bp', 'users_bp']
