"""Phase 1 seed data: B.Tech branches, sample colleges, foundational skills, and demo users."""

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.community import Mentor
from app.models.user import Branch, College, Skill, StudentInterest, StudentProfile, StudentSkill, User


BRANCHES_SEED = [
    {
        "code": "CSE",
        "name": "Computer Science & Engineering",
        "short_name": "CSE",
        "description": "Core software engineering, algorithms, systems architecture, cloud computing, databases, and cybersecurity.",
        "core_focus": "Software Systems, Algorithms, Cloud & Full-Stack Engineering",
    },
    {
        "code": "CSE_DS",
        "name": "CSE (Data Science)",
        "short_name": "CSE Data Science",
        "description": "Statistical modeling, data engineering pipelines, business intelligence, big data analytics, and predictive modeling.",
        "core_focus": "Data Engineering, Analytics, Statistics & ML Systems",
    },
    {
        "code": "CSE_AIML",
        "name": "CSE (Artificial Intelligence & Machine Learning)",
        "short_name": "CSE AI & ML",
        "description": "Deep learning, natural language processing, computer vision, generative AI, and scalable ML deployment.",
        "core_focus": "Machine Learning, Deep Learning, NLP & Generative AI",
    },
    {
        "code": "IT",
        "name": "Information Technology",
        "short_name": "IT",
        "description": "Enterprise software systems, web/mobile applications, networking, DevOps, and information security.",
        "core_focus": "Application Engineering, Cloud Operations & Enterprise IT",
    },
    {
        "code": "ECE",
        "name": "Electronics & Communication Engineering",
        "short_name": "ECE",
        "description": "VLSI chip design, embedded systems, IoT hardware-software co-design, signal processing, and robotics.",
        "core_focus": "Embedded Systems, VLSI, IoT & Hardware Design",
    },
    {
        "code": "EEE",
        "name": "Electrical & Electronics Engineering",
        "short_name": "EEE",
        "description": "Power systems, electric vehicles (EV), renewable energy grids, industrial automation, and control engineering.",
        "core_focus": "Power Systems, EV Technology, Smart Grids & Automation",
    },
    {
        "code": "MECH",
        "name": "Mechanical Engineering",
        "short_name": "Mechanical",
        "description": "CAD/CAE product design, manufacturing systems, thermal engineering, automotive engineering, and robotics.",
        "core_focus": "CAD/CAE Design, Automotive, Manufacturing & Robotics",
    },
    {
        "code": "CIVIL",
        "name": "Civil Engineering",
        "short_name": "Civil",
        "description": "Structural analysis, Building Information Modeling (BIM), construction management, and transportation infrastructure.",
        "core_focus": "Structural Design, BIM, Construction & Infrastructure",
    },
    {
        "code": "CHEM",
        "name": "Chemical Engineering",
        "short_name": "Chemical",
        "description": "Process design, petrochemicals, pharmaceutical manufacturing, reaction engineering, and process simulation.",
        "core_focus": "Process Engineering, Simulation & Industrial Chemistry",
    },
    {
        "code": "BIOTECH",
        "name": "Biotechnology",
        "short_name": "Biotech",
        "description": "Bioinformatics, bioprocess engineering, computational biology, genomics data analysis, and healthcare technology.",
        "core_focus": "Bioinformatics, Bioprocessing & Healthcare Tech",
    },
]

COLLEGES_SEED = [
    {"name": "National Institute of Technology Warangal", "city": "Warangal", "state": "Telangana", "tier": "Institute of National Importance", "website": "https://www.nitw.ac.in"},
    {"name": "Jawaharlal Nehru Technological University Hyderabad", "city": "Hyderabad", "state": "Telangana", "tier": "State Technological University", "website": "https://jntuh.ac.in"},
    {"name": "International Institute of Information Technology Hyderabad", "city": "Hyderabad", "state": "Telangana", "tier": "Premier Autonomous", "website": "https://www.iiit.ac.in"},
    {"name": "Andhra University College of Engineering", "city": "Visakhapatnam", "state": "Andhra Pradesh", "tier": "State University", "website": "https://www.andhrauniversity.edu.in"},
    {"name": "Vellore Institute of Technology", "city": "Vellore", "state": "Tamil Nadu", "tier": "Private Deemed University", "website": "https://vit.ac.in"},
    {"name": "National Institute of Technology Surathkal", "city": "Mangalore", "state": "Karnataka", "tier": "Institute of National Importance", "website": "https://www.nitk.ac.in"},
]

SKILLS_SEED = [
    ("Python", "Programming", True),
    ("Java", "Programming", True),
    ("C++", "Programming", True),
    ("C", "Programming", True),
    ("JavaScript", "Programming", True),
    ("TypeScript", "Programming", True),
    ("SQL", "Data & Databases", True),
    ("Data Structures & Algorithms", "Computer Science", False),
    ("React.js", "Web Development", False),
    ("Node.js", "Web Development", False),
    ("FastAPI", "Backend & APIs", False),
    ("PostgreSQL", "Data & Databases", False),
    ("Docker", "Cloud & DevOps", False),
    ("AWS / Cloud Fundamentals", "Cloud & DevOps", False),
    ("Linux & Networking", "Systems & Security", False),
    ("Cybersecurity Fundamentals", "Systems & Security", False),
    ("Machine Learning", "AI & Data Science", False),
    ("Deep Learning", "AI & Data Science", False),
    ("Pandas & NumPy", "AI & Data Science", False),
    ("Power BI / Tableau", "AI & Data Science", False),
    ("NLP & Transformers", "AI & Data Science", False),
    ("Embedded C", "Core ECE/EEE", True),
    ("Verilog / VLSI", "Core ECE/EEE", True),
    ("IoT & Microcontrollers", "Core ECE/EEE", False),
    ("MATLAB / Simulink", "Core Engineering", False),
    ("PLC & SCADA Automation", "Core ECE/EEE", False),
    ("EV Battery & Power Electronics", "Core ECE/EEE", False),
    ("AutoCAD", "Core Mechanical/Civil", False),
    ("SolidWorks / CAD", "Core Mechanical/Civil", False),
    ("ANSYS / FEA", "Core Mechanical/Civil", False),
    ("Revit / BIM", "Core Mechanical/Civil", False),
    ("STAAD.Pro", "Core Mechanical/Civil", False),
    ("Aspen Plus", "Core Chemical/Bio", False),
    ("Bioinformatics & Biopython", "Core Chemical/Bio", False),
    ("Git & GitHub", "Software Engineering", False),
    ("System Design", "Software Engineering", False),
]


def _slugify(name: str) -> str:
    return (
        name.lower()
        .replace("&", "and")
        .replace("/", "-")
        .replace(".", "")
        .replace(" ", "-")
    )


def seed_phase1_basics(db: Session) -> None:
    """Idempotently seed branches, colleges, core skills, and demo user accounts."""
    for b in BRANCHES_SEED:
        if not db.query(Branch).filter(Branch.code == b["code"]).first():
            db.add(Branch(**b))
    db.flush()

    for c in COLLEGES_SEED:
        if not db.query(College).filter(College.name == c["name"]).first():
            db.add(College(**c))

    for name, category, is_lang in SKILLS_SEED:
        slug = _slugify(name)
        if not db.query(Skill).filter(Skill.slug == slug).first():
            db.add(
                Skill(
                    name=name,
                    slug=slug,
                    category=category,
                    is_programming_language=is_lang,
                    description=f"Industry-relevant competency in {name} ({category}).",
                )
            )
    db.flush()

    # Demo Student
    student_email = "student@careerpath.demo"
    if not db.query(User).filter(User.email == student_email).first():
        cse_branch = db.query(Branch).filter(Branch.code == "CSE").first()
        student_user = User(
            email=student_email,
            full_name="Aarav Reddy",
            password_hash=hash_password("Student@123"),
            role="student",
            is_active=True,
            is_email_verified=True,
            preferred_language="en",
        )
        db.add(student_user)
        db.flush()

        profile = StudentProfile(
            user_id=student_user.id,
            branch_id=cse_branch.id if cse_branch else None,
            college_name="Jawaharlal Nehru Technological University Hyderabad",
            degree="B.Tech",
            current_year=3,
            graduation_year=2027,
            cgpa_or_percentage=8.4,
            programming_languages=["Python", "JavaScript", "SQL"],
            preferred_job_roles=["Full Stack Developer", "Machine Learning Engineer"],
            preferred_locations=["Hyderabad", "Bengaluru", "Remote"],
            career_goals="Build production AI-enabled web applications and prepare for product engineering roles.",
            certifications=["NPTEL Programming in Python", "freeCodeCamp Responsive Web Design"],
            projects_summary=["Campus Event Tracker Web App", "Student Marks Predictor"],
            internship_experience=["Summer Web Intern at Local Tech Startup (2 months, Sample)"],
            achievements=["Smart India Hackathon College Round Finalist"],
            weekly_learning_hours=14,
            learning_streak_days=6,
            profile_completion=85,
        )
        db.add(profile)
        db.flush()

        for skill_name, level, score in [
            ("Python", "intermediate", 72),
            ("JavaScript", "intermediate", 68),
            ("SQL", "intermediate", 65),
            ("React.js", "beginner", 45),
            ("Git & GitHub", "intermediate", 75),
            ("Data Structures & Algorithms", "intermediate", 60),
        ]:
            sk = db.query(Skill).filter(Skill.name == skill_name).first()
            if sk:
                db.add(
                    StudentSkill(
                        student_id=profile.id,
                        skill_id=sk.id,
                        proficiency_level=level,
                        proficiency_score=score,
                        verified_via="self_reported",
                    )
                )

        for interest in ["Full Stack Development", "Artificial Intelligence", "Cloud Systems", "Open Source"]:
            db.add(StudentInterest(student_id=profile.id, interest_name=interest, weight=1.0))

    # Demo Admin
    admin_email = "admin@careerpath.demo"
    if not db.query(User).filter(User.email == admin_email).first():
        db.add(
            User(
                email=admin_email,
                full_name="Platform Administrator",
                password_hash=hash_password("Admin@123"),
                role="admin",
                is_active=True,
                is_email_verified=True,
                preferred_language="en",
            )
        )

    # Demo Mentor
    mentor_email = "mentor@careerpath.demo"
    if not db.query(User).filter(User.email == mentor_email).first():
        mentor_user = User(
            email=mentor_email,
            full_name="Dr. Kavya Sharma",
            password_hash=hash_password("Mentor@123"),
            role="mentor",
            is_active=True,
            is_email_verified=True,
            preferred_language="en",
        )
        db.add(mentor_user)
        db.flush()
        db.add(
            Mentor(
                user_id=mentor_user.id,
                full_name="Dr. Kavya Sharma",
                headline="Principal ML Architect & B.Tech Career Advisor (Sample Mentor)",
                company="Hyderabad AI Research Lab (Sample)",
                years_experience=9,
                branches=["CSE", "CSE_AIML", "CSE_DS", "ECE"],
                expertise_areas=["Machine Learning", "System Design", "Resume Review", "GATE / MS Guidance"],
                bio="Guides B.Tech students across software engineering, applied AI projects, and higher-studies planning.",
                availability="Sat & Sun 5:00 PM - 7:00 PM IST",
                is_available=True,
                is_sample=True,
            )
        )

    db.commit()
