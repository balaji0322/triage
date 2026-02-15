import bcrypt
from datetime import datetime, timedelta
import secrets

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception:
        return False

def generate_session_token() -> str:
    """Generate a secure session token"""
    return secrets.token_urlsafe(32)

# Simple in-memory session store (in production, use Redis or database)
active_sessions = {}

def create_session(user_id: str, user_type: str) -> str:
    """Create a new session and return token"""
    token = generate_session_token()
    active_sessions[token] = {
        'user_id': user_id,
        'user_type': user_type,
        'created_at': datetime.now(),
        'expires_at': datetime.now() + timedelta(hours=24)
    }
    return token

def validate_session(token: str) -> dict:
    """Validate session token and return session data"""
    if token not in active_sessions:
        return None
    
    session = active_sessions[token]
    if datetime.now() > session['expires_at']:
        del active_sessions[token]
        return None
    
    return session

def delete_session(token: str):
    """Delete a session (logout)"""
    if token in active_sessions:
        del active_sessions[token]
