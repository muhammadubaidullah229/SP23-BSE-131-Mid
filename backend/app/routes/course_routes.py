from flask import Blueprint, request, jsonify
from app.models import db, Course, Student, Enrollment
from app.auth_utils import token_required

course_bp = Blueprint('courses', __name__)


@course_bp.route('/', methods=['GET'])
@course_bp.route('', methods=['GET'])
@token_required
def list_courses():
    courses = Course.query.order_by(Course.code.asc()).all()
    return jsonify({
        'success': True,
        'count': len(courses),
        'courses': [c.to_dict() for c in courses]
    }), 200


@course_bp.route('/', methods=['POST'])
@course_bp.route('', methods=['POST'])
@token_required
def add_course():
    data = request.get_json(silent=True) or request.form or {}
    code = str(data.get('code', '')).strip().upper()
    title = str(data.get('title', '')).strip()
    instructor = str(data.get('instructor', '')).strip()
    department = str(data.get('department', 'Software Engineering')).strip() or 'Software Engineering'

    try:
        credit_hours = int(data.get('credit_hours', 3))
        if credit_hours < 1 or credit_hours > 6:
            return jsonify({'success': False, 'message': 'Credit hours must be between 1 and 6.'}), 400
    except (TypeError, ValueError):
        return jsonify({'success': False, 'message': 'Credit hours must be a number.'}), 400

    if not code or not title or not instructor:
        return jsonify({'success': False, 'message': 'Course code, title, and instructor are required.'}), 400

    if Course.query.filter_by(code=code).first():
        return jsonify({'success': False, 'message': f'Course code {code} already exists.'}), 409

    course = Course(
        code=code,
        title=title,
        instructor=instructor,
        department=department,
        credit_hours=credit_hours
    )
    db.session.add(course)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'Course {code}: {title} added to catalog.',
        'course': course.to_dict()
    }), 201


@course_bp.route('/<int:course_id>', methods=['DELETE'])
@token_required
def delete_course(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return jsonify({'success': False, 'message': 'Course not found.'}), 404

    code = course.code
    db.session.delete(course)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Course {code} removed from catalog.'}), 200


@course_bp.route('/enrollments', methods=['GET'])
@token_required
def list_enrollments():
    enrollments = Enrollment.query.order_by(Enrollment.enrolled_at.desc()).all()
    return jsonify({
        'success': True,
        'count': len(enrollments),
        'enrollments': [e.to_dict() for e in enrollments]
    }), 200


@course_bp.route('/enrollments', methods=['POST'])
@token_required
def create_enrollment():
    data = request.get_json(silent=True) or {}
    student_id = data.get('student_id')
    course_id = data.get('course_id')
    semester = str(data.get('semester', 'Fall 2026')).strip() or 'Fall 2026'

    student = db.session.get(Student, student_id) if student_id else None
    course = db.session.get(Course, course_id) if course_id else None
    if not student or not course:
        return jsonify({'success': False, 'message': 'Valid student and course are required.'}), 400

    existing = Enrollment.query.filter_by(student_id=student.id, course_id=course.id).first()
    if existing:
        return jsonify({'success': False, 'message': f'{student.full_name} is already enrolled in {course.code}.'}), 409

    enrollment = Enrollment(student_id=student.id, course_id=course.id, semester=semester, grade='In Progress')
    db.session.add(enrollment)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'{student.full_name} enrolled in {course.code}.',
        'enrollment': enrollment.to_dict()
    }), 201
