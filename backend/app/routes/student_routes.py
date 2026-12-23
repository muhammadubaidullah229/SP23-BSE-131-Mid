from flask import Blueprint, request, jsonify
from sqlalchemy import or_
from app.models import db, Student
from app.auth_utils import token_required

student_bp = Blueprint('students', __name__)


@student_bp.route('/', methods=['GET'])
@student_bp.route('', methods=['GET'])
@token_required
def list_students():
    query = request.args.get('q', '').strip()
    department = request.args.get('department', '').strip()
    status = request.args.get('status', '').strip()

    q = Student.query
    if query:
        pattern = f'%{query}%'
        q = q.filter(
            or_(
                Student.full_name.ilike(pattern),
                Student.reg_number.ilike(pattern),
                Student.email.ilike(pattern)
            )
        )
    if department:
        q = q.filter_by(department=department)
    if status:
        q = q.filter_by(status=status)

    students = q.order_by(Student.id.desc()).all()
    departments = sorted([d[0] for d in db.session.query(Student.department).distinct().all()])

    return jsonify({
        'success': True,
        'count': len(students),
        'departments': departments,
        'students': [s.to_dict() for s in students]
    }), 200


@student_bp.route('/<int:student_id>', methods=['GET'])
@token_required
def get_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'success': False, 'message': 'Student not found.'}), 404
    return jsonify({'success': True, 'student': student.to_dict()}), 200


@student_bp.route('/', methods=['POST'])
@student_bp.route('', methods=['POST'])
@token_required
def add_student():
    data = request.get_json(silent=True) or request.form or {}
    reg_number = str(data.get('reg_number', '')).strip().upper()
    full_name = str(data.get('full_name', '')).strip()
    email = str(data.get('email', '')).strip().lower()
    department = str(data.get('department', 'Software Engineering')).strip() or 'Software Engineering'
    semester = str(data.get('semester', '6th')).strip() or '6th'
    status = str(data.get('status', 'Active')).strip() or 'Active'

    try:
        cgpa = float(data.get('cgpa', 3.5))
        cgpa = max(0.0, min(4.0, cgpa))
    except (TypeError, ValueError):
        return jsonify({'success': False, 'message': 'CGPA must be a number between 0.00 and 4.00.'}), 400

    if not reg_number or not full_name or not email:
        return jsonify({'success': False, 'message': 'Registration number, full name, and email are required.'}), 400

    if Student.query.filter_by(reg_number=reg_number).first():
        return jsonify({'success': False, 'message': f'Student with registration {reg_number} already exists.'}), 409

    if Student.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': f'Student with email {email} already exists.'}), 409

    new_student = Student(
        reg_number=reg_number,
        full_name=full_name,
        email=email,
        department=department,
        semester=semester,
        cgpa=cgpa,
        status=status
    )
    db.session.add(new_student)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Student {full_name} ({reg_number}) enrolled successfully!',
        'student': new_student.to_dict()
    }), 201


@student_bp.route('/<int:student_id>', methods=['PUT', 'PATCH'])
@token_required
def update_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'success': False, 'message': 'Student not found.'}), 404

    data = request.get_json(silent=True) or {}
    if 'full_name' in data and str(data['full_name']).strip():
        student.full_name = str(data['full_name']).strip()
    if 'department' in data and str(data['department']).strip():
        student.department = str(data['department']).strip()
    if 'semester' in data and str(data['semester']).strip():
        student.semester = str(data['semester']).strip()
    if 'status' in data and str(data['status']).strip():
        student.status = str(data['status']).strip()
    if 'cgpa' in data:
        try:
            student.cgpa = max(0.0, min(4.0, float(data['cgpa'])))
        except (TypeError, ValueError):
            return jsonify({'success': False, 'message': 'Invalid CGPA value.'}), 400

    db.session.commit()
    return jsonify({
        'success': True,
        'message': f'Student {student.reg_number} updated successfully.',
        'student': student.to_dict()
    }), 200


@student_bp.route('/<int:student_id>', methods=['DELETE'])
@token_required
def delete_student(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'success': False, 'message': 'Student not found.'}), 404

    reg = student.reg_number
    name = student.full_name
    db.session.delete(student)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Student record for {name} ({reg}) removed.'
    }), 200
