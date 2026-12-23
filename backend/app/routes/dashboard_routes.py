from flask import Blueprint, jsonify, g
from app.models import Student, Course, Enrollment
from app.auth_utils import token_required

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/', methods=['GET'])
@dashboard_bp.route('', methods=['GET'])
@token_required
def get_dashboard():
    students = Student.query.all()
    courses = Course.query.all()
    total_enrollments = Enrollment.query.count()

    total_students = len(students)
    active_students = sum(1 for s in students if s.status == 'Active')
    total_courses = len(courses)
    avg_cgpa = round(sum(s.cgpa for s in students) / total_students, 2) if total_students > 0 else 0.0

    dept_counts = {}
    for s in students:
        dept_counts[s.department] = dept_counts.get(s.department, 0) + 1

    top_students = Student.query.order_by(Student.cgpa.desc()).limit(5).all()

    return jsonify({
        'success': True,
        'user': g.current_user.to_dict(),
        'kpis': {
            'total_students': total_students,
            'active_students': active_students,
            'total_courses': total_courses,
            'total_enrollments': total_enrollments,
            'avg_cgpa': avg_cgpa
        },
        'department_distribution': [
            {
                'department': dept,
                'count': count,
                'percentage': round((count / total_students) * 100) if total_students > 0 else 0
            }
            for dept, count in sorted(dept_counts.items(), key=lambda x: -x[1])
        ],
        'top_students': [s.to_dict() for s in top_students]
    }), 200
