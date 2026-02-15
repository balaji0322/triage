from flask import request, jsonify
from functools import wraps
from auth import validate_session

def require_auth(user_type=None):
    """
    Decorator to require authentication for API endpoints.
    
    Args:
        user_type: Optional user type to restrict access ('hospital', 'ambulance', 'admin')
    
    Usage:
        @require_auth()  # Any authenticated user
        @require_auth('hospital')  # Only hospitals
        @require_auth('ambulance')  # Only ambulances
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # Get token from Authorization header
            auth_header = request.headers.get('Authorization')
            
            if not auth_header:
                return jsonify({'error': 'No authorization token provided'}), 401
            
            # Extract token (format: "Bearer <token>")
            try:
                token = auth_header.replace('Bearer ', '').strip()
            except:
                token = auth_header
            
            # Validate session
            session = validate_session(token)
            
            if not session:
                return jsonify({'error': 'Invalid or expired token'}), 401
            
            # Check user type if specified
            if user_type and session['user_type'] != user_type:
                return jsonify({'error': f'Access forbidden. Requires {user_type} role.'}), 403
            
            # Attach user info to request
            request.user = {
                'id': session['user_id'],
                'type': session['user_type']
            }
            
            return f(*args, **kwargs)
        
        return wrapper
    return decorator

def get_current_user():
    """Get current authenticated user from request context"""
    return getattr(request, 'user', None)
