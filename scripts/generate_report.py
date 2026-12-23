"""
Generates the Terminal Examination Fall 2026 submission report (.docx)
for SP23-BSE-131 — EduCore 3-Tier Student Management System.
"""
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT_PATH = os.path.join(ROOT, 'SP23-BSE-131_Terminal_Report.docx')


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    return h


def add_code_block(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.name = 'Consolas'
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    return p


def add_screenshot_placeholder(doc, label):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f'\n[ INSERT SCREENSHOT HERE: {label} ]\n')
    r.italic = True
    r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    r.font.size = Pt(9.5)
    doc.add_paragraph()


def main():
    doc = Document()

    # Title / Cover Header
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = title.add_run('COMSATS UNIVERSITY ISLAMABAD\nLahore Campus — Department of Computer Science\n')
    r1.bold = True
    r1.font.size = Pt(15)
    r1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = sub.add_run('Terminal Examination Fall 2026 Report\nCSC418 — DevOps for Cloud Computing')
    r2.bold = True
    r2.font.size = Pt(13)

    doc.add_paragraph()

    # Metadata table
    meta = [
        ('Student Name', 'Muhammad Ubaidullah'),
        ('Registration No.', 'SP23-BSE-131'),
        ('Program / Batch', 'BS(SE) / SP23'),
        ('Course Instructor', 'Dr. M. Hasanain Ch'),
        ('Project Title', 'EduCore — 3-Tier Student Management System'),
        ('Exam / Viva Dates', '21 December 2026 / Viva: 23 December 2026'),
        ('GitHub Repository', 'https://github.com/muhammadubaidullah229/SP23-BSE-131-Mid'),
        ('Total Marks', '50 Marks (Sections A–E)')
    ]
    tbl = doc.add_table(rows=len(meta), cols=2)
    tbl.style = 'Table Grid'
    for i, (k, v) in enumerate(meta):
        tbl.cell(i, 0).paragraphs[0].add_run(k).bold = True
        tbl.cell(i, 1).text = v

    doc.add_page_break()

    # 1. Project Overview & 3-Tier Architecture
    add_heading(doc, '1. Project Overview & 3-Tier Architecture', 1)
    doc.add_paragraph(
        'Continuing from the mid-term evaluation project, EduCore (Student Management System) has been '
        're-architected into a complete, decoupled 3-tier cloud-native application:'
    )
    add_code_block(doc, (
        'User / Browser\n'
        '     |\n'
        '     v  (http://localhost:8080 or http://localhost:30080)\n'
        '[Tier 1: Frontend — Nginx 1.27 Alpine (frontend/Dockerfile)]\n'
        '   Separated HTML pages + Modular CSS + Vanilla JS\n'
        '   Reverse proxy: /api/* -> BACKEND_URL\n'
        '     |\n'
        '     v  (http://backend:5000 | http://backend-service:5000)\n'
        '[Tier 2: Backend API — Flask + SQLAlchemy + Gunicorn (backend/Dockerfile)]\n'
        '   REST endpoints: Auth, Dashboard KPIs, Students CRUD, Courses, /api/health\n'
        '     |\n'
        '     v  (postgresql+psycopg2://...:5432/educore_db)\n'
        '[Tier 3: Database — PostgreSQL 15 Alpine (database/Dockerfile)]\n'
        '   Schema init.sql + Persistent Volume (educore_db_data / database-pvc)'
    ))

    # 2. Section A
    add_heading(doc, '2. Section A: Containerization (10 Marks)', 1)
    add_heading(doc, 'Task A1: Separate Dockerfiles', 2)
    doc.add_paragraph('• frontend/Dockerfile — Nginx serving modular HTML/CSS/JS with envsubst reverse proxy template and healthcheck.')
    doc.add_paragraph('• backend/Dockerfile — Python 3.11 slim image running Flask REST API via Gunicorn as non-root appuser.')
    doc.add_paragraph('• database/Dockerfile — PostgreSQL 15 Alpine image executing init.sql on initial volume creation with pg_isready healthcheck.')

    add_heading(doc, 'Task A2: Docker Compose Setup (docker-compose.yml)', 2)
    doc.add_paragraph(
        'The root docker-compose.yml orchestrates all three services (database, backend, frontend) on a shared '
        'bridge network (educore_network), enforces startup ordering using healthcheck conditions, and persists '
        'PostgreSQL records using the named volume educore_db_data.'
    )
    add_screenshot_placeholder(doc, 'docker compose ps showing database, backend, and frontend running (healthy)')
    add_screenshot_placeholder(doc, 'docker volume ls and persistence verification output')

    # 3. Section B
    add_heading(doc, '3. Section B: CI/CD Automation — GitHub Actions (10 Marks)', 1)
    doc.add_paragraph(
        'Workflow file: .github/workflows/ci-cd.yml\n'
        'Triggers (Task B2): Automatically runs on push/commit and pull_request targeting the main branch.'
    )
    doc.add_paragraph('Pipeline Stages (Task B1):')
    doc.add_paragraph('1. Build (Frontend & Backend): Python compilation, HTML existence check, JS syntax check (node --check), Dockerfiles & Compose validation.')
    doc.add_paragraph('2. Automated Tests: Runs pytest backend API tests (6 cases), boots the live 3-tier Compose stack, executes 10 Selenium E2E browser tests, and uploads test_results.log artifact.')
    doc.add_paragraph('3. Docker Build & Push: Builds and tags frontend, backend, and database images and pushes them to Docker Hub using repository secrets.')
    doc.add_paragraph('4. Deploy to Kubernetes: Provisions a Kind cluster inside the runner, loads the images, applies k8s/ manifests, verifies rollout status, pods, services, and /api/health.')
    add_screenshot_placeholder(doc, 'GitHub Actions pipeline run showing all 4 stages completed green')

    # 4. Section C
    add_heading(doc, '4. Section C: Kubernetes on Docker (10 Marks)', 1)
    doc.add_paragraph('Kubernetes manifests are organized inside k8s/:')
    k8s_files = [
        ('configmap.yaml', 'Non-sensitive configuration (DB_HOST=database-service, BACKEND_URL=http://backend-service:5000).'),
        ('secret.yaml', 'Database credentials, Flask SECRET_KEY, and DATABASE_URL.'),
        ('database-pvc.yaml', '1Gi PersistentVolumeClaim for PostgreSQL data persistence.'),
        ('database-deployment.yaml', '1 replica PostgreSQL Deployment + internal ClusterIP Service (5432).'),
        ('backend-deployment.yaml', '2 replica Flask API Deployment + internal ClusterIP Service (5000) with probes.'),
        ('frontend-deployment.yaml', '2 replica Nginx Deployment + LoadBalancer/NodePort Service (localhost:8080 & localhost:30080).')
    ]
    kt = doc.add_table(rows=len(k8s_files) + 1, cols=2)
    kt.style = 'Table Grid'
    kt.cell(0, 0).paragraphs[0].add_run('Manifest File').bold = True
    kt.cell(0, 1).paragraphs[0].add_run('Purpose').bold = True
    for i, (fn, desc) in enumerate(k8s_files, 1):
        kt.cell(i, 0).text = fn
        kt.cell(i, 1).text = desc
    doc.add_paragraph()
    add_screenshot_placeholder(doc, 'kubectl get pods -o wide showing all pods Running and Ready')
    add_screenshot_placeholder(doc, 'kubectl get svc and kubectl get pvc output')
    add_screenshot_placeholder(doc, 'Browser showing running EduCore app at http://localhost:8080 with green 3-tier status pills')

    # 5. Section D
    add_heading(doc, '5. Section D: Selenium Automated Testing (5 Marks)', 1)
    doc.add_paragraph(
        'Test Suite: tests/test_selenium.py (10 E2E cases) + tests/test_data.py (externalized test data) + '
        'tests/test_results.log (dedicated timestamped execution log). Additionally, 6 backend REST API tests '
        'live in tests/test_backend_api.py.'
    )

    log_path = os.path.join(ROOT, 'tests', 'test_results.log')
    if os.path.exists(log_path):
        with open(log_path, 'r', encoding='utf-8', errors='replace') as lf:
            log_text = lf.read().strip()
        add_heading(doc, 'Latest Automated Test Execution Log (tests/test_results.log)', 2)
        add_code_block(doc, log_text)

    add_screenshot_placeholder(doc, 'Terminal screenshot showing pytest 6/6 PASSED and Selenium 10/10 PASSED')

    # 6. Section E Checklist
    add_heading(doc, '6. Section E: Final Submission Checklist (15 Marks)', 1)
    checklist = [
        'Complete 3-tier source code (frontend/, backend/, database/)',
        'Dockerfiles and docker-compose.yml',
        'GitHub Actions workflow (.github/workflows/ci-cd.yml)',
        'Kubernetes manifests (k8s/)',
        'Selenium scripts, test data, API tests, and test_results.log',
        'Screenshots inserted into this report',
        'All files placed inside folder SP23-BSE-131 and zipped as SP23-BSE-131.zip'
    ]
    for item in checklist:
        doc.add_paragraph(f'☐  {item}')

    doc.save(OUT_PATH)
    print(f'Report generated successfully: {OUT_PATH}')


if __name__ == '__main__':
    main()
