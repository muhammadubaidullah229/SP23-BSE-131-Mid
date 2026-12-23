"""
===================================================================
Test Data Suite for Automated Selenium Testing (3-Tier EduCore)
Project: SP23-BSE-131 | CSC418 Terminal Examination Fall 2026
===================================================================
"""

TEST_DATA = {
    "tc01_home": {
        "expected_title": "EduCore",
        "brand_id": "brand-logo",
        "expected_badge": "SP23-BSE-131"
    },
    "tc02_valid_registration": {
        "full_name": "Hamza Automated Student",
        "role": "Student",
        "password": "Password123!",
        "confirm_password": "Password123!"
    },
    "tc04_password_mismatch": {
        "full_name": "Mismatch Tester",
        "reg_number": "SP23-MIS-999",
        "password": "SecurePassword123",
        "confirm_password": "DifferentPassword456"
    },
    "tc05_invalid_login": {
        "username": "non_existent_user_999",
        "password": "WrongPasswordXYZ"
    },
    "tc06_valid_login": {
        "username": "admin",
        "password": "admin123",
        "expected_welcome_name": "Dr. M. Hasanain Ch"
    },
    "tc07_dashboard_kpis": {
        "kpi_ids": [
            "stat-total-students",
            "stat-active-students",
            "stat-total-courses",
            "stat-avg-gpa"
        ]
    },
    "tc08_enroll_student": {
        "department": "Software Engineering",
        "semester": "6th",
        "cgpa": "3.85",
        "status": "Active"
    },
    "tc10_course_and_health": {
        "expected_course_code": "CSC418",
        "health_endpoint": "/api/health",
        "expected_health_status": "healthy"
    }
}
