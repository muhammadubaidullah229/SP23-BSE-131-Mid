from flask import Blueprint, jsonify
from sqlalchemy import text
from app.models import db, Student, Course

health_bp = Blueprint('health', __name__)


def _health_payload():
    db_status = 'healthy'
    stats = {}
    try:
        db.session.execute(text('SELECT 1'))
        stats = {
            'students_count': Student.query.count(),
            'courses_count': Course.query.count()
        }
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'

    healthy = db_status == 'healthy'
    return jsonify({
        'status': 'healthy' if healthy else 'degraded',
        'service': 'educore-backend-api',
        'app_name': 'EduCore Student Management System',
        'reg_number': 'SP23-BSE-131',
        'tier': 'backend',
        'database': db_status,
        'metrics': stats
    }), 200 if healthy else 500


@health_bp.route('/health', methods=['GET'])
def health_root():
    return _health_payload()


@health_bp.route('/api/health', methods=['GET'])
def health_api():
    return _health_payload()


@health_bp.route('/api/public/stats', methods=['GET'])
def public_stats():
    """Public campus statistics consumed by the Frontend landing page."""
    try:
        total_students = Student.query.count()
        total_courses = Course.query.count()
        active_students = Student.query.filter_by(status='Active').count()
        return jsonify({
            'success': True,
            'total_students': total_students,
            'active_students': active_students,
            'total_courses': total_courses
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
