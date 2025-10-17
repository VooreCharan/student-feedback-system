import hashlib
import secrets
from datetime import datetime, timedelta

class Anonymizer:
    @staticmethod
    def create_session_token():
        """Create a unique session token for anonymous feedback"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def create_anonymous_hash(session_token, teacher_id):
        """
        Create an anonymous hash that can't be traced back to student
        Combines session token with teacher ID and timestamp
        """
        timestamp = datetime.now().isoformat()
        combined = f"{session_token}:{teacher_id}:{timestamp}"
        
        # Use SHA-256 for hashing
        hash_object = hashlib.sha256(combined.encode())
        anonymous_hash = hash_object.hexdigest()
        
        return anonymous_hash
    
    @staticmethod
    def verify_session_token(session_token, db_connection):
        """Verify if session token is valid and not expired"""
        cursor = db_connection.cursor()
        
        cursor.execute("""
            SELECT session_id, expires_at, is_active
            FROM feedback_sessions
            WHERE session_token = %s
        """, (session_token,))
        
        session = cursor.fetchone()
        
        if not session:
            return False
        
        # Check if expired
        if session['expires_at'] < datetime.now():
            return False
        
        # Check if active
        if not session['is_active']:
            return False
        
        return True
