# LearnLink — Comprehensive DBMS Capstone Project Report

**Project Title:** LearnLink: Skill-Based Research Project and Mentor Allocation Platform  
**Course:** Database Management Systems (DBMS) — Capstone Project  
**Live Frontend (Vercel):** [https://dbms-nine-eta.vercel.app](https://dbms-nine-eta.vercel.app)  
**Live Backend API (Railway):** [https://dbms-production-3b8092d4.up.railway.app](https://dbms-production-3b8092d4.up.railway.app)  
**GitHub Repository:** [https://github.com/tnujairaj07-ai/DBMS](https://github.com/tnujairaj07-ai/DBMS) (`capstone_project/`)

---

## 1. Executive Summary & Problem Statement

In university engineering programs, students struggle with two disconnected challenges during capstone semesters:
1. **Skill-Gap Discovery & Peer Support:** Students often lack specific technical skills required for their projects (e.g., PyTorch, OpenCV, Docker, SQL optimization) and have no structured way to find verified peer mentors on campus.
2. **Project Team Formation & Faculty Allocation:** Forming balanced teams, tracking proposal readiness, and assigning faculty supervisors within strict supervision capacity limits is traditionally handled through spreadsheets and emails—leading to overloaded faculty, mismatched domains, and zero auditability.

**LearnLink** solves both problems in a single, database-centric platform connecting **Students**, **Peer Mentors**, **Faculty Supervisors**, and **Department Administrators** across two unified tracks:
- **Peer Skill Exchange:** Students declare skills they can teach (`OFFERED`) and skills they want to learn (`WANTED`), showcase proof-of-work GitHub repositories, book 1-on-1 mentoring sessions, and leave verified star reviews.
- **Research Project & Mentor Allocation:** Students form teams, run real-time **Skill-Gap Analysis**, submit formal proposals, rank supervisor preferences, receive explainable faculty allocations protected by ACID row-level locks, and execute auto-generated project milestones.

---

## 2. System Architecture

LearnLink implements a **3-Tier Decoupled Architecture** where business invariants and analytical aggregations live inside the relational database engine rather than solely in application memory:

```
┌──────────────────────────────────────────────────────────────────┐
│                 PRESENTATION LAYER (React 19 + Vite)             │
│  • Tailwind CSS v4, Lucide Icons, Axios, React Router v7         │
│  • Role-Based Portals: Student | Faculty | Admin                 │
│  • Hosted on Vercel (https://dbms-nine-eta.vercel.app)           │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ HTTPS REST API (JSON + Bearer JWT)
┌─────────────────────────────────▼────────────────────────────────┐
│                 APPLICATION LAYER (Flask 3.1 + Gunicorn)         │
│  • Application Factory (create_app) & 8 Modular Blueprints       │
│  • SQLAlchemy ORM + Direct SQL for Stored Procedures & Views     │
│  • Stateless JWT RBAC (@role_required) & CORS Whitelist          │
│  • Hosted on Railway (Python 3.13.18)                            │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ PyMySQL + Connection Pooling
┌─────────────────────────────────▼────────────────────────────────┐
│                 DATA LAYER (MySQL 8.0 — InnoDB Engine)           │
│  • 32 Relational Base Tables in Strict 3NF                       │
│  • 7 Triggers | 2 Stored Procedures | 1 Stored Function          │
│  • 5 Analytical Views | Composite B-Tree Indexes                 │
│  • Hosted on Railway Cloud MySQL 8.0                             │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Database:** MySQL 8.0 (InnoDB, `utf8mb4_unicode_ci`)
- **Backend:** Python 3.10+, Flask 3.1.0, Flask-SQLAlchemy 3.1.1, Flask-JWT-Extended 4.7.1, Flask-CORS 5.0.0, PyMySQL 1.1.1, Gunicorn 23.0.0
- **Frontend:** React 19.3.1, Vite 8.3.4, Tailwind CSS 4.3.3, Axios 1.20.0, React Router DOM 7.18.4, Lucide React 1.61.0
- **Testing:** Python `unittest` live API & database integration suite (7 test suites)

---

## 3. Database Design & 3NF Normalization (Phase 1)

The database schema comprises **32 normalized base tables** grouped into **5 functional modules** (visualized in [`docs/learnlink_er_diagram.png`](./learnlink_er_diagram.png) and [`docs/DATABASE_SCHEMA.md`](./DATABASE_SCHEMA.md)):

| Module | Tables | Key Responsibilities |
|---|---|---|
| **1. Identity & Academic Core** | `departments`, `users`, `student_profiles`, `faculty_profiles`, `research_domains` | Role-based accounts, roll numbers, employee codes, faculty capacity caps, social/portfolio links, mentoring flags |
| **2. Skills & Student Portfolio** | `skill_categories`, `skills`, `user_skills`, `student_projects` | Master skill taxonomy, `OFFERED` vs `WANTED` proficiencies (1–5), proof-of-work GitHub repositories & live demos |
| **3. Ideas, Teams & Proposals** | `project_ideas`, `project_skill_requirements`, `project_teams`, `team_members`, `team_join_requests`, `project_proposals` | Project catalog, skill requirements (`REQUIRED`/`NICE_TO_HAVE`), team formation, join requests, cycle proposals |
| **4. Allocation & Milestones** | `allocation_cycles`, `faculty_expertise`, `faculty_skill_expertise`, `mentor_preferences`, `mentor_recommendations`, `mentor_allocations`, `allocation_audit_logs`, `milestone_templates`, `project_milestones`, `milestone_submissions`, `faculty_feedback` | Academic cycles, explainable recommendation scores, atomic allocations, immutable audit trail, deliverables & rubric grades |
| **5. Peer Learning & Consultations** | `availability_slots`, `peer_requests`, `peer_sessions`, `session_reviews`, `consultation_meetings`, `notifications` | Mentor schedules, 1-on-1 session bookings, star ratings, supervisor consultation minutes, system alerts |

### Normalization Rigor (3NF Compliance)
- **1NF (Atomicity):** All multi-valued attributes (student skills, faculty domain specializations, team memberships, project GitHub portfolios) are decomposed into separate associative tables (`user_skills`, `faculty_expertise`, `team_members`, `student_projects`).
- **2NF (Full Functional Dependency):** Non-key attributes in composite/junction tables depend on the entire candidate key (e.g., `member_role` in `team_members`, `proficiency_level` in `user_skills`, `importance_level` in `project_skill_requirements`).
- **3NF (No Transitive Dependencies):** Department names, supervisor details, and skill metadata are never duplicated inside transactional tables—they are resolved through foreign keys with `ON DELETE CASCADE` / `ON DELETE RESTRICT` integrity rules and `CHECK`/`ENUM` constraints.

---

## 4. Procedural Implementation & Realistic Dataset (Phase 2)

### 4.1 Stored Function
- **`fn_get_team_skill_gap_count(p_team_id INT, p_idea_id INT) RETURNS INT`**: Computes the exact count of `REQUIRED` project skills not covered by any `ACTIVE` member of the team (`OFFERED` skills).

### 4.2 Stored Procedures
- **`sp_allocate_mentor_transaction(...)`**: Executes mentor allocation inside an atomic ACID transaction. Acquires an InnoDB row-level lock (`SELECT ... FOR UPDATE`) on `faculty_profiles`, validates remaining supervision capacity, inserts into `mentor_allocations`, updates `project_proposals.status` to `'ALLOCATED'`, and writes an audit record—rolling back on any constraint failure.
- **`sp_run_cycle_recommendations(p_cycle_id, ...)`**: Batch procedural engine computing compatibility scores across pending proposals and available faculty.

### 4.3 Automated Database Triggers (7 Active Triggers)
1. **`trg_enforce_faculty_capacity`** (`BEFORE INSERT ON mentor_allocations`): Aborts insertion via `SIGNAL SQLSTATE '45000'` if a faculty member's active allocations equal or exceed `max_project_capacity`.
2. **`trg_prevent_multiple_active_allocations`** (`BEFORE INSERT ON mentor_allocations`): Prevents assigning more than one active supervisor to the same proposal.
3. **`trg_log_allocation_audit`** (`AFTER INSERT ON mentor_allocations`): Automatically logs every assignment into `allocation_audit_logs`.
4. **`trg_auto_generate_milestones`** (`AFTER UPDATE ON project_proposals`): Automatically instantiates 5 standard milestones from `milestone_templates` when a proposal transitions to `'ALLOCATED'`.
5. **`trg_milestone_submitted`** (`AFTER INSERT ON milestone_submissions`): Automatically transitions milestone status to `'SUBMITTED'` upon deliverable upload.
6. **`trg_milestone_feedback_decision`** (`AFTER INSERT ON faculty_feedback`): Updates milestone status to `'APPROVED'` or `'REVISIONS_REQUIRED'` based on faculty evaluation.
7. **`trg_recalculate_peer_rating`** (`AFTER INSERT ON session_reviews`): Recalculates the peer mentor's rolling average rating in `student_profiles.avg_peer_rating`.

### 4.4 Realistic University Dataset
Both local and cloud (`railway`) databases are populated via transactional seed scripts with realistic Indian academic data:
- **512 Students** (roll numbers, CGPA, headlines, bios, GitHub/LinkedIn links, offered/wanted skills)
- **106 Faculty Supervisors** (designations, capacities 3–6, domain & skill expertise, availability slots)
- **466 Student GitHub Portfolio Projects** (`student_projects`)
- **12 Specialized Courses / Research Domains** & **29 Categorized Skills**
- **66 Project Ideas**, **124 Project Teams** (**446** active memberships), **92 Proposals**, **62 Active Allocations**, **310 Milestones**, **81 Submissions**, **121 Peer Requests**, **101 Peer Sessions**, **81 Verified Reviews**, and **40 Consultation Meetings**.

---

## 5. Query, Reporting & Index Optimization (Phase 3)

### 5.1 Analytical Database Views (5 Views)
- **`vw_team_skill_gaps`**: Cross-references project skill requirements against active team member skills.
- **`vw_faculty_workload`**: Real-time active project count, capacity utilization percentage, and remaining slots per faculty member.
- **`vw_project_milestone_progress`**: Tracks total milestones, completed weightage percentage, and average faculty rubric scores.
- **`vw_peer_mentor_rankings`**: Ranks student peer mentors by verified `avg_peer_rating`, review count, and completed sessions.
- **`vw_department_analytics`**: Executive KPIs aggregating students, faculty, teams, allocations, and peer ratings per department.

### 5.2 Explainable Matching Algorithm
Recommendations are scored transparently out of 100 points:
- **Domain Fit:** 40% (`faculty_expertise` level)
- **Skill Overlap:** 25% (`faculty_skill_expertise` vs project required skills)
- **Student Preference Rank:** 15% (`mentor_preferences` rank 1–3)
- **Capacity Headroom:** 10%
- **Workload Balance:** 10%

### 5.3 Index Optimization & `EXPLAIN` Verification
Composite indexes (such as `idx_alloc_faculty_status` on `mentor_allocations(faculty_id, status)`) eliminate full table scans on reporting queries. Verified live `EXPLAIN` output on faculty workload aggregation:
- `faculty_profiles` (`f`): `type: index` (`uq_faculty_user`, `rows: 106`, `Using index; Using temporary`)
- `mentor_allocations` (`m`): `type: ref` (`idx_alloc_faculty_status`, `rows: 1`, `Using index` — covering index lookup)
- `users` (`u`): `type: eq_ref` (`PRIMARY`, `rows: 1`)

---

## 6. Security, Concurrency Control & Testing (Phase 4)

- **Authentication & RBAC:** Passwords are salted and hashed with Werkzeug/bcrypt. Stateless HMAC-SHA256 JWT tokens carry user identity and `role` claims, enforced on endpoints via `@jwt_required()` and `@role_required(...)`. Students can only modify their own profiles, skills, portfolio projects, and team leader actions.
- **ACID Concurrency Safety:** Mentor allocations use `SELECT ... FOR UPDATE` row locking and explicit `COMMIT`/`ROLLBACK` handling to prevent race conditions during simultaneous allocation requests.
- **Automated Verification:** All 7 backend integration test suites (`backend/test_phase1_api.py` through `backend/test_phase5_api.py`) execute against live MySQL and pass (`Ran 7 tests in 5.149s. OK`), covering skill-gap calculations, explainable scoring, stored procedure allocations, milestone triggers, peer rating triggers, and executive views.

---

## 7. Full-Stack Application & Role-Based UI (Phase 5)

LearnLink runs as a single connected full-stack application with zero disconnected scripts:
- **Student Portal:**
  - **Dashboard:** Full-screen 3-panel layout with active track cards, monthly calendar, and upcoming deadlines.
  - **My Skills & Profile:** Editable academic profile, availability toggles (`Open to Peer Mentor`, `Looking for Capstone Projects`), GitHub Proof-of-Work portfolio CRUD, 5-bar skill matrix, active teams, and peer reviews.
  - **Public Student Profile (`/students/:userId`):** Portfolio view visible to peers and faculty with direct **Book 1-on-1 Session** and team collaboration actions.
  - **Courses & Mentors:** 12-course catalog with drill-down pill tabs (**Specialized Faculty Supervisors** vs **Qualified Peer Mentors**) and live search inside each tab.
  - **Teams & Skill-Gap Analysis:** Dual tabs (*My Teams* & *University Team Directory*), team roster skills, and Team Leader controls to add/remove required project skills with live coverage calculation.
  - **Proposals, Milestones, Peer Mentors & Consultations:** Complete submission, preference ranking, deliverable upload, live search, and meeting scheduling workflows.
- **Faculty Portal:** Supervisor Evaluation Queue (rubric grading & approval decisions), Course & Specialization manager (with live search across all 12 courses and 29 skills), and Consultation Meeting minutes.
- **Admin Portal:** Allocation Command Center (`sp_allocate_mentor_transaction`), Audit Logs, Milestone Reports, and Executive Department Analytics.

---

## 8. Real-World Scalability & Future Scope

- **Read Replica Compatibility:** Heavy analytical dashboards (`vw_department_analytics`, `vw_peer_mentor_rankings`, `vw_project_milestone_progress`) rely on read-only views and covering indexes, allowing effortless horizontal scaling with MySQL Read Replicas.
- **Multi-Institution Extensibility:** The `departments` and `allocation_cycles` foreign-key hierarchy supports multi-campus expansion, external industry co-mentors, and semester-over-semester historical archiving without altering core tables.

---

## 9. Project Documentation Index
- **Architecture Specification:** [`docs/ARCHITECTURE.md`](./ARCHITECTURE.md)
- **Database Schema & Data Dictionary:** [`docs/DATABASE_SCHEMA.md`](./DATABASE_SCHEMA.md)
- **Visual ER Diagram (PNG & SVG):** [`docs/learnlink_er_diagram.png`](./learnlink_er_diagram.png) | [`docs/learnlink_er_diagram.svg`](./learnlink_er_diagram.svg)
- **5-Phase Evaluation Scorecard:** [`docs/EVALUATION_REPORT.md`](./EVALUATION_REPORT.md)
- **Phased Checklist & Logs:** [`docs/PHASES_AND_CHECKLIST.md`](./PHASES_AND_CHECKLIST.md) | [`docs/PROJECT_LOGS.md`](./PROJECT_LOGS.md)
