import time
from flask import Flask, jsonify
from app.config import Config
from app.models import db, User, Student, Course, Enrollment


def seed_initial_data():
    """Seeds default university users, students, courses, and enrollments if empty."""
    if User.query.count() == 0:
        admin_user = User(
            username='admin',
            email='admin@university.edu.pk',
            full_name='Dr. M. Hasanain Ch',
            role='Administrator',
            reg_number='FA22-FAC-001'
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)

        student_user = User(
            username='student',
            email='sp23-bse-131@university.edu.pk',
            full_name='Muhammad Ubaidullah',
            role='Student',
            reg_number='SP23-BSE-131'
        )
        student_user.set_password('student123')
        db.session.add(student_user)

    if Student.query.count() == 0:
        students_data = [
            Student(reg_number='SP23-BSE-131', full_name='Muhammad Ubaidullah', email='sp23-bse-131@university.edu.pk', department='Software Engineering', semester='6th', cgpa=3.82, status='Active'),
            Student(reg_number='FA23-BCS-045', full_name='Ayesha Tariq', email='fa23-bcs-045@university.edu.pk', department='Computer Science', semester='6th', cgpa=3.65, status='Active'),
            Student(reg_number='SP23-BSE-019', full_name='Bilal Ahmed', email='sp23-bse-019@university.edu.pk', department='Software Engineering', semester='6th', cgpa=3.41, status='Active'),
            Student(reg_number='FA23-BAI-088', full_name='Zainab Fatima', email='fa23-bai-088@university.edu.pk', department='Artificial Intelligence', semester='5th', cgpa=3.91, status='Active'),
            Student(reg_number='SP22-BCS-112', full_name='Usman Khan', email='sp22-bcs-112@university.edu.pk', department='Computer Science', semester='8th', cgpa=3.28, status='Graduated'),
            Student(reg_number='FA23-BCY-034', full_name='Danish Ali', email='fa23-bcy-034@university.edu.pk', department='Cyber Security', semester='5th', cgpa=3.55, status='Active'),
        ]
        db.session.add_all(students_data)

    if Course.query.count() == 0:
        courses_data = [
            Course(code='CSC418', title='DevOps for Cloud Computing', credit_hours=3, instructor='Dr. M. Hasanain Ch', department='Software Engineering'),
            Course(code='CSC339', title='Software Design & Architecture', credit_hours=3, instructor='Dr. Farhan Riaz', department='Software Engineering'),
            Course(code='CSC471', title='Distributed Systems & Microservices', credit_hours=3, instructor='Prof. Sajjad Mohsin', department='Computer Science'),
            Course(code='AI302', title='Deep Learning & Neural Networks', credit_hours=4, instructor='Dr. Samina Khalid', department='Artificial Intelligence'),
            Course(code='SEC410', title='Network Security & Cryptography', credit_hours=3, instructor='Engr. Tariq Mehmood', department='Cyber Security'),
        ]
        db.session.add_all(courses_data)

    db.session.commit()

    if Enrollment.query.count() == 0:
        s1 = Student.query.filter_by(reg_number='SP23-BSE-131').first()
        c1 = Course.query.filter_by(code='CSC418').first()
        c2 = Course.query.filter_by(code='CSC339').first()
        if s1 and c1:
            db.session.add(Enrollment(student_id=s1.id, course_id=c1.id, semester='Fall 2026', grade='In Progress'))
        if s1 and c2:
            db.session.add(Enrollment(student_id=s1.id, course_id=c2.id, semester='Fall 2026', grade='A'))
        db.session.commit()


def create_app(config_class=Config, init_db=True):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Enable CORS (uses Flask-CORS when installed, with clean header fallback)
    try:
        from flask_cors import CORS
        CORS(app, supports_credentials=True)
    except ImportError:
        @app.after_request
        def add_cors_headers(response):
            response.headers['Access-Control-Allow-Origin'] = '*'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            return response

    db.init_app(app)

    # Register API Blueprints
    from app.routes.health_routes import health_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.student_routes import student_bp
    from app.routes.course_routes import course_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(student_bp, url_prefix='/api/students')
    app.register_blueprint(course_bp, url_prefix='/api/courses')

    @app.route('/', methods=['GET'])
    def api_root():
        return jsonify({
            'service': 'EduCore Backend REST API',
            'version': '2.0.0',
            'student_reg': 'SP23-BSE-131',
            'endpoints': {
                'health': '/api/health',
                'public_stats': '/api/public/stats',
                'auth': '/api/auth/{register,login,me,logout}',
                'dashboard': '/api/dashboard',
                'students': '/api/students',
                'courses': '/api/courses',
                'enrollments': '/api/courses/enrollments'
            }
        }), 200

    if init_db:
        with app.app_context():
            # Retry briefly in case PostgreSQL container is still initializing
            for attempt in range(1, 6):
                try:
                    db.create_all()
                    seed_initial_data()
                    break
                except Exception as exc:
                    if attempt == 5:
                        print(f'[WARN] Database initialization failed after 5 attempts: {exc}')
                    else:
                        time.sleep(2)

    return app
