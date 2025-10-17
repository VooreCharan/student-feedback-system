from flask import Blueprint, request, jsonify
from models import Teacher

teachers_bp = Blueprint('teachers', __name__)

@teachers_bp.route('/', methods=['GET'])
def get_all_teachers():
    """Get all teachers"""
    try:
        teachers = Teacher.get_all()
        
        teachers_list = []
        for teacher in teachers:
            teachers_list.append({
                'teacher_id': str(teacher['teacher_id']),
                'name': teacher['name'],
                'email': teacher['email'],
                'department': teacher['department'],
                'subjects': teacher['subjects'],
                'employee_id': teacher['employee_id']
            })
        
        return jsonify(teachers_list), 200
        
    except Exception as e:
        print(f"Error fetching teachers: {e}")
        return jsonify({'error': 'Failed to fetch teachers'}), 500

@teachers_bp.route('/<teacher_id>', methods=['GET'])
def get_teacher(teacher_id):
    """Get single teacher by ID"""
    try:
        teacher = Teacher.get_by_id(teacher_id)
        
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        return jsonify({
            'teacher_id': str(teacher['teacher_id']),
            'name': teacher['name'],
            'email': teacher['email'],
            'department': teacher['department'],
            'subjects': teacher['subjects'],
            'employee_id': teacher['employee_id']
        }), 200
        
    except Exception as e:
        print(f"Error fetching teacher: {e}")
        return jsonify({'error': 'Failed to fetch teacher'}), 500

@teachers_bp.route('/', methods=['POST'])
def create_teacher():
    """Create new teacher (admin only)"""
    try:
        data = request.json
        
        required_fields = ['name', 'email', 'department', 'employee_id']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        teacher = Teacher.create(
            name=data.get('name'),
            email=data.get('email'),
            department=data.get('department'),
            subjects=data.get('subjects', []),
            employee_id=data.get('employee_id')
        )
        
        return jsonify({
            'message': 'Teacher created successfully',
            'teacher_id': str(teacher['teacher_id']),
            'name': teacher['name']
        }), 201
        
    except Exception as e:
        print(f"Error creating teacher: {e}")
        return jsonify({'error': 'Failed to create teacher'}), 500
