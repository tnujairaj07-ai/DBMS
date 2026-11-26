"""
Generates a formatted Microsoft Word (.docx) Capstone Project Report
at docs/LearnLink_Capstone_Project_Report.docx, including styled tables
and the embedded LearnLink ER Diagram.
"""
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_styled_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'

    hdr_cells = table.rows[0].cells
    for idx, text in enumerate(headers):
        hdr_cells[idx].text = text
        set_cell_shading(hdr_cells[idx], '1E293B')
        for p in hdr_cells[idx].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(10)
                r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = 'F8FAFC' if r_idx % 2 == 1 else 'FFFFFF'
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = val
            set_cell_shading(row_cells[c_idx], bg)
            for p in row_cells[c_idx].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5)
                    r.font.color.rgb = RGBColor(30, 41, 59)

    doc.add_paragraph()


def add_bullet(doc, bold_prefix, text):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        r_bold = p.add_run(bold_prefix)
        r_bold.bold = True
        r_bold.font.size = Pt(10.5)
    r_text = p.add_run(text)
    r_text.font.size = Pt(10.5)


def build_docx():
    doc = Document()

    # Base Normal style
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(30, 41, 59)

    # Title Block
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t_run = title_p.add_run('LearnLink — Skill-Based Research Project and Mentor Allocation Platform')
    t_run.bold = True
    t_run.font.size = Pt(20)
    t_run.font.color.rgb = RGBColor(15, 23, 42)

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    s_run = sub_p.add_run('Comprehensive DBMS Capstone Project Report (Phases 1–5)')
    s_run.font.size = Pt(13)
    s_run.font.color.rgb = RGBColor(79, 70, 229)

    meta_lines = [
        ('Course: ', 'Database Management Systems (DBMS) — Capstone Project'),
        ('Live Frontend (Vercel): ', 'https://dbms-nine-eta.vercel.app'),
        ('Live Backend API (Railway): ', 'https://dbms-production-3b8092d4.up.railway.app'),
        ('GitHub Repository: ', 'https://github.com/tnujairaj07-ai/DBMS (folder: capstone_project/)'),
    ]
    for k, v in meta_lines:
        mp = doc.add_paragraph()
        mp.paragraph_format.space_after = Pt(2)
        rk = mp.add_run(k)
        rk.bold = True
        rv = mp.add_run(v)

    doc.add_paragraph()

    # Section 1: Executive Summary
    doc.add_heading('1. Executive Summary & Problem Statement', level=1)
    doc.add_paragraph(
        'In university engineering programs, students face two major hurdles during capstone semesters: '
        '(1) discovering peers who can mentor them on specific technical skills, and (2) forming balanced '
        'project teams, submitting proposals, and receiving faculty supervision within strict faculty capacity limits.'
    )
    doc.add_paragraph(
        'LearnLink addresses both challenges in a single database-centric full-stack application connecting '
        'Students, Peer Mentors, Faculty Supervisors, and Department Administrators across two integrated tracks:'
    )
    add_bullet(doc, 'Peer Skill Exchange: ', 'Students declare skills they offer and wish to learn, showcase GitHub proof-of-work repositories, book 1-on-1 mentoring sessions, and submit verified star reviews.')
    add_bullet(doc, 'Research Project & Mentor Allocation: ', 'Students form teams, run real-time Skill-Gap Analysis, submit formal proposals, rank supervisor preferences, receive explainable faculty allocations protected by ACID row-level locks, and execute auto-generated milestones.')

    # Section 2: System Architecture
    doc.add_heading('2. System Architecture & Technology Stack', level=1)
    doc.add_paragraph(
        'LearnLink follows a 3-Tier Decoupled Architecture where core integrity rules, concurrency locks, '
        'and analytical aggregations execute directly inside MySQL 8.0 (InnoDB):'
    )
    add_styled_table(
        doc,
        ['Layer', 'Technology Stack', 'Hosting / Role'],
        [
            ['Presentation Layer', 'React 19.3, Vite 8.3, Tailwind CSS v4, Axios, React Router v7', 'Vercel (https://dbms-nine-eta.vercel.app)'],
            ['Application Layer', 'Python 3.13, Flask 3.1, Flask-SQLAlchemy, Flask-JWT-Extended, Gunicorn', 'Railway (8 Modular REST Blueprints + RBAC)'],
            ['Data Layer', 'MySQL 8.0 (InnoDB, utf8mb4_unicode_ci)', 'Railway Cloud MySQL (32 Tables, 5 Views, 7 Triggers, 2 SPs, 1 Function)'],
        ]
    )

    # Section 3: Phase 1 - Database Design
    doc.add_heading('3. Database Design & 3NF Normalization (Phase 1)', level=1)
    doc.add_paragraph(
        'The relational schema consists of 32 normalized base tables in strict Third Normal Form (3NF), '
        'organized into 5 functional modules:'
    )
    add_styled_table(
        doc,
        ['Module', 'Tables Included', 'Core Purpose'],
        [
            ['1. Identity & Academic Core', 'departments, users, student_profiles, faculty_profiles, research_domains', 'Role-based accounts, roll numbers, faculty capacity caps, social links, mentoring flags'],
            ['2. Skills & Student Portfolio', 'skill_categories, skills, user_skills, student_projects', 'Skill taxonomy, OFFERED/WANTED proficiencies (1-5), GitHub proof-of-work projects'],
            ['3. Ideas, Teams & Proposals', 'project_ideas, project_skill_requirements, project_teams, team_members, team_join_requests, project_proposals', 'Idea catalog, required skills, team rosters, join requests, cycle proposals'],
            ['4. Allocation & Milestones', 'allocation_cycles, faculty_expertise, faculty_skill_expertise, mentor_preferences, mentor_recommendations, mentor_allocations, allocation_audit_logs, milestone_templates, project_milestones, milestone_submissions, faculty_feedback', 'Allocation cycles, explainable matching, ACID allocations, audit logs, milestone tracking'],
            ['5. Peer Learning & Consultations', 'availability_slots, peer_requests, peer_sessions, session_reviews, consultation_meetings, notifications', 'Mentor schedules, 1-on-1 peer sessions, star reviews, supervisor consultation minutes'],
        ]
    )
    add_bullet(doc, '1NF (Atomicity): ', 'All multi-valued fields (skills, domains, team members, GitHub projects) are decomposed into associative tables.')
    add_bullet(doc, '2NF (Full Functional Dependency): ', 'Non-key attributes in junction tables depend on the entire composite candidate key.')
    add_bullet(doc, '3NF (No Transitive Dependencies): ', 'Lookup metadata is referenced strictly via foreign keys with ON DELETE CASCADE / RESTRICT and CHECK / ENUM constraints.')

    # Embed ER Diagram if present
    docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'docs')
    er_png = os.path.join(docs_dir, 'learnlink_er_diagram.png')
    if os.path.exists(er_png):
        doc.add_heading('3.1 Entity-Relationship (ER) Diagram', level=2)
        doc.add_paragraph('Figure 1 below illustrates all 32 LearnLink base tables and 50 foreign-key relationships:')
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(er_png, width=Inches(6.3))

    # Section 4: Phase 2 - Procedural Implementation
    doc.add_heading('4. Procedural Implementation & Realistic Dataset (Phase 2)', level=1)
    add_bullet(doc, 'Stored Function — fn_get_team_skill_gap_count(p_team_id, p_idea_id): ', 'Returns the exact count of REQUIRED project skills missing from active team members.')
    add_bullet(doc, 'Stored Procedure — sp_allocate_mentor_transaction(...): ', 'Acquires an InnoDB row lock (SELECT ... FOR UPDATE) on faculty_profiles, validates capacity, creates the allocation, updates proposal status to ALLOCATED, and records an audit log inside an atomic transaction.')
    add_bullet(doc, 'Stored Procedure — sp_run_cycle_recommendations(...): ', 'Batch recommendation scoring engine across pending proposals and eligible faculty.')

    doc.add_heading('4.1 Automated Database Triggers (7 Active Triggers)', level=2)
    triggers = [
        ['trg_enforce_faculty_capacity', 'BEFORE INSERT ON mentor_allocations', 'Aborts insert (SIGNAL 45000) if faculty load >= max_project_capacity'],
        ['trg_prevent_multiple_active_allocations', 'BEFORE INSERT ON mentor_allocations', 'Prevents assigning multiple active supervisors to one proposal'],
        ['trg_log_allocation_audit', 'AFTER INSERT ON mentor_allocations', 'Logs every allocation event into allocation_audit_logs'],
        ['trg_auto_generate_milestones', 'AFTER UPDATE ON project_proposals', 'Instantiates 5 milestone deliverables when status becomes ALLOCATED'],
        ['trg_milestone_submitted', 'AFTER INSERT ON milestone_submissions', 'Transitions milestone status to SUBMITTED on upload'],
        ['trg_milestone_feedback_decision', 'AFTER INSERT ON faculty_feedback', 'Sets milestone status to APPROVED or REVISIONS_REQUIRED'],
        ['trg_recalculate_peer_rating', 'AFTER INSERT ON session_reviews', 'Recalculates student_profiles.avg_peer_rating automatically'],
    ]
    add_styled_table(doc, ['Trigger Name', 'Timing & Event', 'Enforced Business Invariant'], triggers)

    doc.add_heading('4.2 Realistic Seeded Dataset', level=2)
    doc.add_paragraph(
        'The live MySQL database is populated with interconnected Indian university data: '
        '512 Students, 106 Faculty Supervisors, 466 GitHub Portfolio Projects, 12 Specialized Courses, '
        '29 Skills, 66 Project Ideas, 124 Project Teams (446 memberships), 92 Proposals, 62 Active Allocations, '
        '310 Milestones, 81 Submissions, 121 Peer Requests, 101 Peer Sessions, 81 Verified Reviews, and 40 Consultations.'
    )

    # Section 5: Phase 3 - Queries, Views & Indexing
    doc.add_heading('5. Query, Reporting & Index Optimization (Phase 3)', level=1)
    add_styled_table(
        doc,
        ['Database View', 'Analytical Purpose'],
        [
            ['vw_team_skill_gaps', 'Cross-references project skill requirements against active team member skills'],
            ['vw_faculty_workload', 'Real-time supervisor project count, capacity utilization %, and remaining slots'],
            ['vw_project_milestone_progress', 'Tracks milestone completion count, weightage progress %, and average rubric scores'],
            ['vw_peer_mentor_rankings', 'Leaderboard ranking peer mentors by verified rating, reviews, and completed sessions'],
            ['vw_department_analytics', 'Department-level KPIs for proposals, allocations, students, and peer mentoring'],
        ]
    )
    doc.add_paragraph(
        'Explainable Matching Formula: Domain Fit (40%) + Skill Overlap (25%) + Student Preference Rank (15%) + '
        'Capacity Headroom (10%) + Workload Balance (10%).'
    )
    doc.add_paragraph(
        'Index Optimization (EXPLAIN Verification): Composite index idx_alloc_faculty_status on '
        'mentor_allocations(faculty_id, status) converts full table scans into covering index lookups '
        '(type: ref, rows: 1, Extra: Using index).'
    )

    # Section 6: Phase 4 - Security & Testing
    doc.add_heading('6. Security, Concurrency Control & Testing (Phase 4)', level=1)
    add_bullet(doc, 'Authentication & RBAC: ', 'Salted password hashing with Werkzeug/bcrypt and stateless HMAC-SHA256 JWT tokens enforced via @jwt_required() and @role_required(...) decorators for STUDENT, FACULTY, and ADMIN.')
    add_bullet(doc, 'ACID Transactions: ', 'Critical updates wrap multi-table operations in transactions with SELECT ... FOR UPDATE row locks and explicit COMMIT / ROLLBACK handling.')
    add_bullet(doc, 'Automated Integration Testing: ', 'All 7 live API & database test suites (test_phase1_api.py through test_phase5_api.py) pass against MySQL (Ran 7 tests in 5.149s. OK).')

    # Section 7: Phase 5 - Full-Stack UI & Scalability
    doc.add_heading('7. Full-Stack Application & Scalability (Phase 5)', level=1)
    add_bullet(doc, 'Student Portal: ', '3-panel Dashboard, My Skills & GitHub Portfolio, Public Student Profile (/students/:userId), 12-Course & Mentor Catalog with pill tabs and live search, Dual Teams Hub + Skill-Gap Analysis with leader skill controls, Proposals, Milestones, Peer Mentors, and Consultations.')
    add_bullet(doc, 'Faculty Portal: ', 'Supervisor Evaluation Queue, Course & Specialization manager (with live search across 12 courses and 29 skills), and Consultation Meeting minutes.')
    add_bullet(doc, 'Admin Portal: ', 'Allocation Command Center, Audit Logs, Milestone Reports, and Executive Department Analytics.')
    add_bullet(doc, 'Enterprise Scalability: ', 'Analytical views are read-replica compatible, and row-level locking ensures zero double-booking or over-allocation under concurrent semester deadlines.')

    out_path = os.path.join(docs_dir, 'LearnLink_Capstone_Project_Report.docx')
    doc.save(out_path)
    print(f"Successfully generated Word report at: {out_path} ({os.path.getsize(out_path)} bytes)")


if __name__ == '__main__':
    build_docx()
