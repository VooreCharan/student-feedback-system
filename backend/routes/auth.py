from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from models import Student, Database
from utils.anonymizer import Anonymizer
from config import Config

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Student registration endpoint"""
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        roll_number = data.get('roll_number')
        department = data.get('department')
        
        # Validation
        if not all([username, password, email, roll_number]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        if len(password) < 8:
            return jsonify({'error': 'Password must be at least 8 characters'}), 400
        
        # Check if username already exists
        existing_user = Student.get_by_username(username)
        if existing_user:
            return jsonify({'error': 'Username already exists'}), 409
        
        # Hash password
        password_hash = generate_password_hash(password)
        
        # Create student
        student = Student.create(username, password_hash, email, roll_number, department)
        
        return jsonify({
            'message': 'Registration successful',
            'student_id': str(student['student_id']),
            'username': student['username']
        }), 201
        
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'error': 'Registration failed'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Student login - creates anonymous session"""
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        # Get student
        student = Student.get_by_username(username)
        
        if not student:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Verify password
        if not check_password_hash(student['password_hash'], password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Create anonymous session token
        session_token = Anonymizer.create_session_token()
        
        # Store session in database
        db = Database()
        cursor = db.get_cursor()
        
        expires_at = datetime.now() + timedelta(hours=Config.SESSION_TIMEOUT_HOURS)
        
        cursor.execute("""
            INSERT INTO feedback_sessions (session_token, expires_at)
            VALUES (%s, %s)
            RETURNING session_id
        """, (session_token, expires_at))
        
        session_data = cursor.fetchone()
        db.commit()
        db.close()
        
        # Set Flask session
        session['session_token'] = session_token
        session['username'] = username
        session.permanent = True
        
        return jsonify({
            'message': 'Login successful',
            'session_token': session_token,
            'username': username
        }), 200
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout and invalidate session"""
    try:
        session_token = session.get('session_token')
        
        if session_token:
            # Deactivate session in database
            db = Database()
            cursor = db.get_cursor()
            
            cursor.execute("""
                UPDATE feedback_sessions
                SET is_active = FALSE
                WHERE session_token = %s
            """, (session_token,))
            
            db.commit()
            db.close()
        
        # Clear Flask session
        session.clear()
        
        return jsonify({'message': 'Logout successful'}), 200
        
    except Exception as e:
        print(f"Logout error: {e}")
        return jsonify({'error': 'Logout failed'}), 500

@auth_bp.route('/check-session', methods=['GET'])
def check_session():
    """Check if current session is valid"""
    try:
        session_token = session.get('session_token')
        username = session.get('username')
        
        if not session_token:
            return jsonify({'authenticated': False}), 200
        
        db = Database()
        if Anonymizer.verify_session_token(session_token, db.conn):
            db.close()
            return jsonify({
                'authenticated': True,
                'username': username
            }), 200
        else:
            db.close()
            session.clear()
            return jsonify({'authenticated': False}), 200
            
    except Exception as e:
        print(f"Session check error: {e}")
        return jsonify({'authenticated': False}), 500
