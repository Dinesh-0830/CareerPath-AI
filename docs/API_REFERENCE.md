# CareerPath AI — REST API Reference

Interactive OpenAPI / Swagger documentation is served live at `/docs` and ReDoc at `/redoc`.

| Prefix | Responsibilities |
| :--- | :--- |
| `/api/auth` | Register, login, logout, forgot-password, reset-password, verify-email, `/me`, delete account |
| `/api/branches` | List active engineering branches, colleges, branch detail |
| `/api/students` | Get/update student profile, skills, interests, avatar upload, branch comparison |
| `/api/skills` | Skills catalog + `/gap-analysis` |
| `/api/careers` | Career categories, branch-filtered roles, details, `/simulate-change` |
| `/api/assessments` | Assessment questions, submit/score, attempt history |
| `/api/recommendations` | Generate/fetch hybrid recommendations, `/evaluation-metrics` (Precision@K, Recall@K, NDCG@K) |
| `/api/courses` | Filterable courses (NPTEL, SWAYAM, freeCodeCamp, Coursera, edX, YouTube, Docs) + progress tracking |
| `/api/roadmaps` | Personalize roadmaps, toggle step completion, AI Study Planner |
| `/api/companies` | Industry/branch/location filtered companies and hiring workflows |
| `/api/salaries` | Domestic & international salary intelligence with provenance |
| `/api/jobs` | Job & internship listings with profile fit score + application tracker |
| `/api/projects` | 42+ project blueprints, SVG illustrations, AI recommendations, progress, PPT outline |
| `/api/resumes` | Secure PDF upload (PyMuPDF), ATS scoring, PDF report download, delete |
| `/api/interviews` | Categorized interview questions, rubric-scored simulator evaluation, history |
| `/api/higher-studies` | M.Tech, MS, MBA, GATE, PSU, UPSC, SSC, Banking, State Engineering exams |
| `/api/scholarships` | Scholarships finder & aggregated certification directory |
| `/api/assistant` | Bilingual (EN + TE) RAG chatbot, suggested prompts, conversation history |
| `/api/progress` | Student progress dashboard summary + downloadable Career Roadmap PDF |
| `/api/notifications` | Student notifications and read-state management |
| `/api/mentors` | Mentor directory & mentor profile updates |
| `/api/community` | Forum posts/comments/upvotes, project team finder, bookmarks, placements, news, AI feedback |
| `/api/admin` | RBAC-protected platform analytics, user/role management, content CRUD, notifications, audit logs |
| `/api/intelligence` | AI Career Twin, 3/6/12-month Roadmap Generator, Smart Skill Prediction, Salary Predictor, Placement Readiness Score, Career Demand Analyzer, Multi-Career Comparison, Career Decision Simulator |
| `/api/prep` | Text-only Chat Mock Interviewer, AI Resume Builder (multi-template + PDF), Job Description Decoder, Job Match Analyzer, AI Project Evaluator, Learning Difficulty Detector |
| `/api/arena` | Sandboxed Coding Practice Arena (Python, SQL, Java, C, C++, DSA), GitHub Profile Analyzer, Hackathon Finder, Team Collaboration Workspace, Privacy-Safe Student Leaderboard |
| `/api/student-services` | Smart Daily Planner (with missed-task rescheduling), Mentor Booking System, Digital Achievement Passport, Parent / Faculty Scoped Progress Sharing |
