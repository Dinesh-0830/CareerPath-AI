"""Phase 8 seed data: Higher Studies, Govt/PSU Exams, Scholarships, Mentors, Placements, News, Forum, Teams."""

from sqlalchemy.orm import Session

from app.models.community import CareerNews, ForumPost, Mentor, PlacementStatistic, Team
from app.models.opportunities import Exam, Scholarship
from app.models.user import User


EXAMS_SEED = [
    {
        "name": "GATE (Graduate Aptitude Test in Engineering)",
        "category": "higher_studies",
        "sub_category": "M.Tech",
        "conducting_body": "IITs & IISc (Rotational Organizing Institute)",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"],
        "eligibility": "B.Tech 3rd/4th year or graduates in Engineering/Science.",
        "exam_pattern": "3 hours | 65 questions | 100 marks (15 General Aptitude + 85 Core Subject MCQ/MSQ/NAT).",
        "application_timeline": "Registration: Aug–Sep | Exam: February | Results: March",
        "preparation_resources": ["NPTEL Subject Lectures", "Previous 15-Year GATE Papers", "Standard Textbooks"],
        "official_url": "https://gate2026.iitg.ac.in/",
        "data_status": "verified_official",
    },
    {
        "name": "MS Abroad (GRE + IELTS / TOEFL)",
        "category": "higher_studies",
        "sub_category": "MS",
        "conducting_body": "ETS (GRE/TOEFL) & British Council/IDP (IELTS)",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"],
        "eligibility": "4-year B.Tech degree with strong CGPA, SOP, LORs, and research/project portfolio.",
        "exam_pattern": "GRE General (Analytical Writing, Verbal, Quantitative) + IELTS/TOEFL English proficiency.",
        "application_timeline": "Fall Intake Deadlines: Nov–Jan (1 year prior) | Spring Intake: Jul–Sep",
        "preparation_resources": ["ETS Official GRE Guide", "Research Paper Writing & GitHub Portfolio"],
        "official_url": "https://www.ets.org/gre.html",
        "data_status": "verified_official",
    },
    {
        "name": "CAT (Common Admission Test — MBA / PGDM)",
        "category": "higher_studies",
        "sub_category": "MBA",
        "conducting_body": "Indian Institutes of Management (IIMs)",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"],
        "eligibility": "Bachelor's degree with >= 50% marks (45% for reserved categories); final-year students eligible.",
        "exam_pattern": "2 hours | 3 sections: VARC, DILR, Quantitative Ability (MCQ + TITA).",
        "application_timeline": "Registration: Aug–Sep | Exam: Last Sunday of November",
        "preparation_resources": ["Mock Test Series", "Data Interpretation Sets", "Business Reading"],
        "official_url": "https://iimcat.ac.in/",
        "data_status": "verified_official",
    },
    {
        "name": "PSU Recruitment via GATE (ONGC, NTPC, IOCL, BHEL, PGCIL)",
        "category": "government_jobs",
        "sub_category": "PSU",
        "conducting_body": "Central Public Sector Undertakings",
        "eligible_branches": ["MECH", "EEE", "ECE", "CIVIL", "CHEM", "CSE"],
        "eligibility": "Valid GATE score in relevant engineering paper + >= 60-65% B.Tech aggregate (varies by PSU).",
        "exam_pattern": "Shortlisting via GATE Score followed by Group Discussion / Personal Interview.",
        "application_timeline": "PSU Portals Open: Jan–Apr following GATE notification",
        "preparation_resources": ["GATE Core Rank Top 500-1500", "PSU HR + Technical Interview Prep"],
        "official_url": "https://www.ncs.gov.in/",
        "data_status": "verified_official",
    },
    {
        "name": "UPSC Engineering Services Examination (ESE / IES)",
        "category": "government_jobs",
        "sub_category": "UPSC",
        "conducting_body": "Union Public Service Commission (UPSC)",
        "eligible_branches": ["CIVIL", "MECH", "EEE", "ECE"],
        "eligibility": "Engineering degree in Civil, Mechanical, Electrical, or Electronics & Telecom.",
        "exam_pattern": "Stage 1: Prelims (GS + Tech) | Stage 2: Mains (Descriptive Tech) | Stage 3: Personality Test.",
        "application_timeline": "Notification: Sep | Prelims: Feb | Mains: June",
        "preparation_resources": ["UPSC ESE Syllabus & Previous Mains Papers", "Standard Core Reference Books"],
        "official_url": "https://upsc.gov.in/",
        "data_status": "verified_official",
    },
    {
        "name": "SSC Junior Engineer (SSC JE)",
        "category": "government_jobs",
        "sub_category": "SSC",
        "conducting_body": "Staff Selection Commission (SSC)",
        "eligible_branches": ["CIVIL", "MECH", "EEE"],
        "eligibility": "Degree or Diploma in Civil, Mechanical, or Electrical Engineering.",
        "exam_pattern": "Paper-I (CBT: General Intelligence, GA, Core Engg) + Paper-II (CBT Core Technical).",
        "application_timeline": "Annual Cycle: Spring / Mid-Year Notification",
        "preparation_resources": ["SSC Official Syllabus", "Objective Technical Question Banks"],
        "official_url": "https://ssc.gov.in/",
        "data_status": "verified_official",
    },
    {
        "name": "IBPS Specialist Officer (IT Officer) & Banking Exams",
        "category": "government_jobs",
        "sub_category": "Banking",
        "conducting_body": "Institute of Banking Personnel Selection (IBPS)",
        "eligible_branches": ["CSE", "IT", "ECE", "CSE_DS", "CSE_AIML"],
        "eligibility": "4-year Engineering Degree in CS/IT/ECE or allied electronics/telecommunications.",
        "exam_pattern": "Prelims (Reasoning, English, Quant) + Mains (Professional Knowledge IT/CS) + Interview.",
        "application_timeline": "Notification: Aug–Sep | Prelims: Nov | Mains: Dec–Jan",
        "preparation_resources": ["DBMS, Networking, OS, Data Structures, Banking Awareness"],
        "official_url": "https://www.ibps.in/",
        "data_status": "verified_official",
    },
    {
        "name": "State PSC Assistant Executive Engineer (AEE / AE)",
        "category": "government_jobs",
        "sub_category": "State Engg",
        "conducting_body": "State Public Service Commissions (TGPSC / APPSC / KPSC etc.)",
        "eligible_branches": ["CIVIL", "MECH", "EEE", "ECE"],
        "eligibility": "B.Tech/B.E. in respective engineering discipline as per state notification.",
        "exam_pattern": "General Studies + Core Engineering Papers (Objective CBT/OMR).",
        "application_timeline": "As per State Government Vacancy Notifications",
        "preparation_resources": ["State Engineering Codes", "GATE/IES Core Objective Practice"],
        "official_url": "https://www.tspsc.gov.in/",
        "data_status": "verified_official",
    },
]


SCHOLARSHIPS_SEED = [
    {
        "name": "AICTE Pragati & Saksham Scholarship Schemes",
        "provider": "AICTE / Ministry of Education, India",
        "category": "Government",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"],
        "eligibility_summary": "AICTE-approved B.Tech students meeting family income and merit/category criteria (Pragati for girl students).",
        "benefit_amount": "₹50,000 per annum",
        "deadline": "Oct–Dec (Annual NSP Window)",
        "official_url": "https://scholarships.gov.in/",
    },
    {
        "name": "Prime Minister's Research Fellowship (PMRF)",
        "provider": "Ministry of Education, Govt. of India",
        "category": "Merit",
        "eligible_branches": ["CSE", "CSE_AIML", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"],
        "eligibility_summary": "Direct PhD admission at IITs/IISc/NITs for top-performing B.Tech/M.Tech scholars (CGPA >= 8.0).",
        "benefit_amount": "₹70,000 – ₹80,000 / month + ₹2 Lakh annual research grant",
        "deadline": "Twice Yearly (Spring / Autumn Cycles)",
        "official_url": "https://www.pmrf.in/",
    },
    {
        "name": "DAAD Study Scholarships (Germany MS)",
        "provider": "German Academic Exchange Service (DAAD)",
        "category": "International",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "ECE", "EEE", "MECH", "CIVIL"],
        "eligibility_summary": "Graduating/graduated B.Tech students applying to Master's programs in Germany.",
        "benefit_amount": "Monthly stipend (~€934/mo) + travel & health insurance",
        "deadline": "Oct–Nov (Annual Cycle)",
        "official_url": "https://www.daad.in/",
    },
    {
        "name": "GATE M.Tech Teaching Assistantship Stipend",
        "provider": "Ministry of Education / AICTE",
        "category": "Merit",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"],
        "eligibility_summary": "GATE-qualified students admitted to regular M.Tech programs at IITs, NITs, and AICTE institutes.",
        "benefit_amount": "₹12,400 / month",
        "deadline": "May–July (COAP / CCMT Counseling)",
        "official_url": "https://www.aicte-india.org/",
    },
]


MENTORS_SEED = [
    {
        "full_name": "Rohan Deshmukh (Sample Mentor)",
        "headline": "Senior Staff Backend Engineer · Distributed Systems",
        "company": "CloudScale Systems (Sample)",
        "years_experience": 8,
        "branches": ["CSE", "IT", "CSE_DS"],
        "expertise_areas": ["System Design", "FastAPI / Go", "PostgreSQL", "Cloud Interviews"],
        "bio": "Helps 3rd & 4th year B.Tech students structure backend projects and crack product interviews.",
        "availability": "Sundays 11:00 AM - 1:00 PM IST",
    },
    {
        "full_name": "Meghana Rao (Sample Mentor)",
        "headline": "Principal Silicon Verification Engineer",
        "company": "SemiCore Technologies (Sample)",
        "years_experience": 10,
        "branches": ["ECE", "EEE"],
        "expertise_areas": ["VLSI", "Verilog / SystemVerilog", "Embedded C", "GATE ECE"],
        "bio": "Advises ECE/EEE students on RTL verification portfolios, Qualcomm/TI prep, and M.Tech VLSI tracks.",
        "availability": "Saturdays 4:00 PM - 6:00 PM IST",
    },
    {
        "full_name": "Arjun Nair (Sample Mentor)",
        "headline": "Lead EV Powertrain & CAE Architect",
        "company": "VoltDrive Mobility (Sample)",
        "years_experience": 7,
        "branches": ["MECH", "EEE", "CIVIL"],
        "expertise_areas": ["EV Battery Systems", "SolidWorks & FEA", "BIM & PSU Interviews"],
        "bio": "Mentors core engineering students on EV/CAD capstones, GET placements, and PSU interview prep.",
        "availability": "Wednesdays & Saturdays 7:00 PM IST",
    },
]


PLACEMENTS_SEED = [
    ("CSE", "2025-26", 89.5, 9.2, 42.0, ["TCS", "Zoho", "Microsoft", "Amazon", "Infosys"], 12.0),
    ("CSE_AIML", "2025-26", 88.0, 9.5, 38.0, ["Microsoft", "Qualcomm", "TCS Digital", "Accenture"], 15.0),
    ("CSE_DS", "2025-26", 86.0, 8.8, 32.0, ["Deloitte", "TCS", "Mu Sigma", "Walmart Labs"], 14.0),
    ("IT", "2025-26", 85.0, 8.2, 30.0, ["Zoho", "Infosys", "Wipro", "Cognizant"], 13.0),
    ("ECE", "2025-26", 79.0, 7.1, 28.0, ["Qualcomm", "Tata Elxsi", "Texas Instruments", "TCS"], 22.0),
    ("EEE", "2025-26", 74.0, 6.4, 21.0, ["Tata Motors", "L&T", "Schneider Electric", "PSUs"], 25.0),
    ("MECH", "2025-26", 71.0, 5.8, 18.0, ["Tata Motors", "L&T", "Mahindra", "Bosch"], 24.0),
    ("CIVIL", "2025-26", 68.0, 5.4, 15.0, ["L&T", "Shapoorji Pallonji", "Tata Projects"], 28.0),
]


NEWS_SEED = [
    ("India Semiconductor Mission & VLSI Hiring Momentum (Sample Brief)", "Semiconductors", "Growing fabless design and OSAT investments are expanding entry-level RTL, Verification, and Embedded opportunities for ECE/EEE graduates.", "2026-11-28", ["ECE", "EEE", "CSE"]),
    ("EV & Battery Localization Drives Core Engineering Demand (Sample Brief)", "EV & Core", "Electric two-wheeler and passenger EV expansion increases demand for BMS, thermal FEA, and power electronics engineers.", "2026-11-25", ["EEE", "MECH", "ECE"]),
    ("AI Engineering Roles Prioritize RAG Evaluation & SQL Foundations (Sample Brief)", "AI & Software", "Hiring managers increasingly evaluate candidates on clean APIs, SQL competence, and measurable RAG/ML evaluation rather than prompt demos alone.", "2026-11-22", ["CSE", "CSE_AIML", "CSE_DS", "IT"]),
]


def seed_phase8_ecosystem(db: Session) -> None:
    if db.query(Exam).count() == 0:
        for e in EXAMS_SEED:
            db.add(
                Exam(
                    **e,
                    source_name=f"{e['conducting_body']} Official Portal",
                    source_url=e["official_url"],
                    collection_date="2026-11-25",
                    last_verified_date="2026-12-01",
                    licensing_notes="Always check official portal notifications for exact annual dates.",
                )
            )

    if db.query(Scholarship).count() == 0:
        for s in SCHOLARSHIPS_SEED:
            db.add(
                Scholarship(
                    **s,
                    source_name=f"{s['provider']} Portal",
                    source_url=s["official_url"],
                    collection_date="2026-11-25",
                    last_verified_date="2026-12-01",
                    data_status="verified_official",
                    licensing_notes="Verify annual income/CGPA thresholds on official scholarship portal.",
                )
            )

    existing_mentor_names = {m.full_name for m in db.query(Mentor).all()}
    for m in MENTORS_SEED:
        if m["full_name"] not in existing_mentor_names:
            db.add(Mentor(**m, is_available=True, is_sample=True))

    if db.query(PlacementStatistic).count() == 0:
        for br, yr, rate, med, hi, recs, hs in PLACEMENTS_SEED:
            db.add(
                PlacementStatistic(
                    branch_code=br,
                    academic_year=yr,
                    placement_rate_pct=rate,
                    median_lpa=med,
                    highest_lpa=hi,
                    top_recruiters=recs,
                    higher_studies_pct=hs,
                    source_name="CareerPath AI Sample College Placement Dataset",
                    source_url=None,
                    collection_date="2026-11-25",
                    last_verified_date="2026-12-01",
                    data_status="seeded_demo",
                    licensing_notes="Sample placement benchmark dataset for analytics visualization.",
                )
            )

    if db.query(CareerNews).count() == 0:
        for title, cat, summ, dt, brs in NEWS_SEED:
            db.add(
                CareerNews(
                    title=title,
                    category=cat,
                    summary=summ,
                    published_date=dt,
                    relevant_branches=brs,
                    source_name="CareerPath AI Curated Briefs (Sample)",
                    collection_date="2026-11-28",
                    last_verified_date="2026-12-01",
                    data_status="seeded_demo",
                )
            )

    demo_student = db.query(User).filter(User.email == "student@careerpath.demo").first()
    if demo_student and db.query(ForumPost).count() == 0:
        db.add(
            ForumPost(
                author_id=demo_student.id,
                author_name=demo_student.full_name,
                branch_code="CSE",
                category="Project Advice",
                title="Tips for structuring a FastAPI + React B.Tech Final-Year Project?",
                content="Looking for feedback on deploying PostgreSQL + FastAPI + React with Docker and writing clean pytest integration tests for faculty evaluation.",
                tags=["FastAPI", "React", "Final Year"],
                upvotes=7,
            )
        )
    if demo_student and db.query(Team).count() == 0:
        db.add(
            Team(
                creator_id=demo_student.id,
                name="Smart Campus AI Squad",
                project_topic="AI Document Intelligence & RAG Assistant",
                branch_preference="CSE / CSE_AIML / ECE",
                needed_skills=["Python", "React.js", "PostgreSQL"],
                max_members=4,
                description="Building a final-year capstone project with PyMuPDF, TF-IDF/RAG, and React dashboard. Seeking 2 collaborators.",
                is_open=True,
            )
        )

    db.commit()
