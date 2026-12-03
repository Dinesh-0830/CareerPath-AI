"""Seed data for Advanced Feature Expansion: Coding Arena, Hackathons, Career Demand, Team Workspace, Daily Planner."""

from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.models.community import Team
from app.models.expansion import (
    AchievementPassport,
    CareerDemandRecord,
    CodingChallenge,
    DailyTask,
    Hackathon,
    TeamResource,
    TeamTask,
)
from app.models.user import StudentProfile, User


CODING_CHALLENGES_SEED = [
    {
        "title": "Two Sum Indices (DSA Arrays)",
        "slug": "two-sum-python",
        "language": "python",
        "topic": "Data Structures & Algorithms",
        "difficulty": "beginner",
        "problem_statement": "Given a list of integers `nums` and an integer `target`, implement `solve(nums, target)` returning the indices `[i, j]` of the two numbers such that they add up to `target`.",
        "starter_code": "def solve(nums, target):\n    seen = {}\n    for i, val in enumerate(nums):\n        if target - val in seen:\n            return [seen[target - val], i]\n        seen[val] = i\n    return []",
        "sample_input": "nums = [2, 7, 11, 15], target = 9",
        "sample_output": "[0, 1]",
        "test_cases": [
            {"input": {"nums": [2, 7, 11, 15], "target": 9}, "expected": [0, 1]},
            {"input": {"nums": [3, 2, 4], "target": 6}, "expected": [1, 2]},
            {"input": {"nums": [3, 3], "target": 6}, "expected": [0, 1]},
        ],
        "hints": ["Use a hash map (dict) to look up complements in O(1) average time."],
    },
    {
        "title": "Valid Parentheses Stack Check (DSA)",
        "slug": "valid-parentheses-python",
        "language": "python",
        "topic": "Data Structures & Algorithms",
        "difficulty": "intermediate",
        "problem_statement": "Implement `solve(s)` returning `True` if brackets `()[]{}` in string `s` are validly balanced, else `False`.",
        "starter_code": "def solve(s):\n    stack = []\n    pairs = {')': '(', ']': '[', '}': '{'}\n    for ch in s:\n        if ch in pairs:\n            if not stack or stack.pop() != pairs[ch]:\n                return False\n        else:\n            stack.append(ch)\n    return len(stack) == 0",
        "sample_input": "s = '({[]})'",
        "sample_output": "True",
        "test_cases": [
            {"input": {"s": "({[]})"}, "expected": True},
            {"input": {"s": "([)]"}, "expected": False},
            {"input": {"s": "()[]{}"}, "expected": True},
        ],
        "hints": ["Push opening brackets onto a stack and match on closing brackets."],
    },
    {
        "title": "Longest Substring Without Repeating Characters (DSA)",
        "slug": "longest-unique-substring-python",
        "language": "python",
        "topic": "Data Structures & Algorithms",
        "difficulty": "advanced",
        "problem_statement": "Implement `solve(s)` returning the length of the longest substring without duplicate characters.",
        "starter_code": "def solve(s):\n    last_pos = {}\n    left = 0\n    best = 0\n    for right, ch in enumerate(s):\n        if ch in last_pos and last_pos[ch] >= left:\n            left = last_pos[ch] + 1\n        last_pos[ch] = right\n        best = max(best, right - left + 1)\n    return best",
        "sample_input": "s = 'abcabcbb'",
        "sample_output": "3",
        "test_cases": [
            {"input": {"s": "abcabcbb"}, "expected": 3},
            {"input": {"s": "bbbbb"}, "expected": 1},
            {"input": {"s": "pwwkew"}, "expected": 3},
        ],
        "hints": ["Use a sliding window with a dictionary tracking last-seen character indices."],
    },
    {
        "title": "Top Branch Performers Query (SQL)",
        "slug": "top-branch-students-sql",
        "language": "sql",
        "topic": "SQL",
        "difficulty": "beginner",
        "problem_statement": "Write a SQL SELECT query returning `name, cgpa` of all students in branch `'CSE'` with `cgpa >= 8.0`, ordered by `cgpa DESC`.",
        "starter_code": "SELECT name, cgpa FROM students WHERE branch = 'CSE' AND cgpa >= 8.0 ORDER BY cgpa DESC;",
        "sample_input": "Table: students(id, name, branch, cgpa)",
        "sample_output": "[['Aarav', 8.9], ['Divya', 8.4]]",
        "sql_setup_script": "CREATE TABLE students (id INTEGER, name TEXT, branch TEXT, cgpa REAL); INSERT INTO students VALUES (1, 'Aarav', 'CSE', 8.9), (2, 'Kiran', 'ECE', 8.7), (3, 'Divya', 'CSE', 8.4), (4, 'Rohan', 'CSE', 7.5);",
        "test_cases": [
            {"expected_rows": [["Aarav", 8.9], ["Divya", 8.4]]},
        ],
        "hints": ["Filter with WHERE branch = 'CSE' AND cgpa >= 8.0 and sort with ORDER BY cgpa DESC."],
    },
    {
        "title": "Department Salary Aggregation (SQL)",
        "slug": "dept-avg-salary-sql",
        "language": "sql",
        "topic": "SQL",
        "difficulty": "intermediate",
        "problem_statement": "Write a SQL query returning `department, ROUND(AVG(salary_lpa), 1) AS avg_lpa` grouped by `department` where average salary > 7.0, ordered by `avg_lpa DESC`.",
        "starter_code": "SELECT department, ROUND(AVG(salary_lpa), 1) AS avg_lpa FROM placements GROUP BY department HAVING AVG(salary_lpa) > 7.0 ORDER BY avg_lpa DESC;",
        "sample_input": "Table: placements(id, department, salary_lpa)",
        "sample_output": "[['AIML', 11.0], ['CSE', 9.0]]",
        "sql_setup_script": "CREATE TABLE placements (id INTEGER, department TEXT, salary_lpa REAL); INSERT INTO placements VALUES (1, 'CSE', 8.0), (2, 'CSE', 10.0), (3, 'AIML', 11.0), (4, 'MECH', 5.5);",
        "test_cases": [
            {"expected_rows": [["AIML", 11.0], ["CSE", 9.0]]},
        ],
        "hints": ["Use GROUP BY department and filter aggregates using HAVING."],
    },
    {
        "title": "Binary Search in Sorted Array (Java)",
        "slug": "binary-search-java",
        "language": "java",
        "topic": "Data Structures & Algorithms",
        "difficulty": "beginner",
        "problem_statement": "Write a Java method `public static int binarySearch(int[] arr, int target)` returning the index of `target` or `-1` if absent.",
        "starter_code": "public class Solution {\n    public static int binarySearch(int[] arr, int target) {\n        int left = 0, right = arr.length - 1;\n        while (left <= right) {\n            int mid = left + (right - left) / 2;\n            if (arr[mid] == target) return mid;\n            if (arr[mid] < target) left = mid + 1;\n            else right = mid - 1;\n        }\n        return -1;\n    }\n}",
        "sample_input": "arr = [1, 3, 5, 7, 9], target = 7",
        "sample_output": "3",
        "test_cases": [{"required_tokens": ["binarySearch", "while", "mid", "return"], "expected": 3}],
        "hints": ["Avoid integer overflow by computing mid = left + (right - left) / 2."],
    },
    {
        "title": "Bitwise Parity & Register Mask (C)",
        "slug": "bitwise-register-c",
        "language": "c",
        "topic": "Embedded & Core C",
        "difficulty": "intermediate",
        "problem_statement": "Write a C function `int countSetBits(unsigned int n)` that counts the number of 1-bits in an unsigned integer using Brian Kernighan's algorithm.",
        "starter_code": "int countSetBits(unsigned int n) {\n    int count = 0;\n    while (n) {\n        n &= (n - 1);\n        count++;\n    }\n    return count;\n}",
        "sample_input": "n = 13 (binary 1101)",
        "sample_output": "3",
        "test_cases": [{"required_tokens": ["countSetBits", "while", "n - 1", "return"], "expected": 3}],
        "hints": ["Clearing the lowest set bit with n &= (n - 1) iterates only once per set bit."],
    },
    {
        "title": "Merge Intervals (C++)",
        "slug": "merge-intervals-cpp",
        "language": "cpp",
        "topic": "Data Structures & Algorithms",
        "difficulty": "intermediate",
        "problem_statement": "Write a C++ function `vector<vector<int>> mergeIntervals(vector<vector<int>>& intervals)` that sorts and merges overlapping intervals.",
        "starter_code": "#include <vector>\n#include <algorithm>\nusing namespace std;\n\nvector<vector<int>> mergeIntervals(vector<vector<int>>& intervals) {\n    sort(intervals.begin(), intervals.end());\n    vector<vector<int>> merged;\n    for (auto& iv : intervals) {\n        if (merged.empty() || merged.back()[1] < iv[0]) merged.push_back(iv);\n        else merged.back()[1] = max(merged.back()[1], iv[1]);\n    }\n    return merged;\n}",
        "sample_input": "[[1,3],[2,6],[8,10]]",
        "sample_output": "[[1,6],[8,10]]",
        "test_cases": [{"required_tokens": ["mergeIntervals", "sort", "push_back", "return"], "expected": "[[1,6],[8,10]]"}],
        "hints": ["Sort intervals by start time, then compare current start against merged.back()[1]."],
    },
]


HACKATHONS_SEED = [
    {
        "title": "Smart India Hackathon (SIH)",
        "organizer": "Ministry of Education Innovation Cell & AICTE",
        "category": "innovation_challenge",
        "mode": "hybrid",
        "location": "Nodal Centers Across India",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"],
        "eligibility": "All Indian B.Tech students forming a 6-member team (including at least 1 female member per SIH guidelines).",
        "team_size": "6 Members",
        "registration_deadline": "2027-08-31",
        "official_url": "https://www.sih.gov.in/",
        "description": "India's flagship nationwide innovation hackathon solving software and hardware problem statements from ministries and industry.",
        "data_status": "verified_external",
    },
    {
        "title": "TCS CodeVita Global Coding Contest",
        "organizer": "Tata Consultancy Services",
        "category": "coding_competition",
        "mode": "online",
        "location": "Online / Global",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL"],
        "eligibility": "Undergraduate/Postgraduate engineering students graduating in 2026-2029.",
        "team_size": "Individual",
        "registration_deadline": "2027-09-15",
        "official_url": "https://codevita.tcsapps.com/",
        "description": "Global algorithmic programming competition offering direct interview opportunities and cash prizes.",
        "data_status": "verified_external",
    },
    {
        "title": "Google Solution Challenge (India / GDG Campus)",
        "organizer": "Google Developer Groups on Campus",
        "category": "hackathon",
        "mode": "online",
        "location": "Online",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE"],
        "eligibility": "University students building solutions aligned with UN Sustainable Development Goals.",
        "team_size": "1-4 Members",
        "registration_deadline": "2027-03-31",
        "official_url": "https://developers.google.com/community/gdsc-solution-challenge",
        "description": "Build web, mobile, or AI prototypes addressing real community challenges using modern cloud and AI tools.",
        "data_status": "verified_external",
    },
    {
        "title": "Flipkart GRiD Engineering Challenge (Sample Cycle)",
        "organizer": "Flipkart",
        "category": "hackathon",
        "mode": "online",
        "location": "Online + Finale Bengaluru",
        "eligible_branches": ["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE"],
        "eligibility": "B.Tech students across software development, robotics, and information security tracks.",
        "team_size": "1-3 Members",
        "registration_deadline": "2027-07-20",
        "official_url": "https://unstop.com/",
        "description": "Annual engineering campus challenge featuring coding rounds, architecture prototypes, and PPO/internship interviews.",
        "data_status": "seeded_demo",
    },
    {
        "title": "B.Tech Campus Core & EV Innovation Sprint (Demo Event)",
        "organizer": "CareerPath AI Partner Campus Network (Sample)",
        "category": "college_event",
        "mode": "offline",
        "location": "Hyderabad / Warangal Campus Hubs",
        "eligible_branches": ["ECE", "EEE", "MECH", "CIVIL"],
        "eligibility": "2nd, 3rd, and 4th year B.Tech core engineering teams.",
        "team_size": "2-4 Members",
        "registration_deadline": "2027-02-25",
        "official_url": "https://www.aicte-india.org/",
        "description": "Sample college-level hardware and simulation sprint covering EV BMS, smart grids, CAD automation, and IoT structural monitoring.",
        "data_status": "seeded_demo",
    },
]


DEMAND_SEED = [
    ("AI Engineer", "CSE_AIML", 94, 28.5, ["Bengaluru", "Hyderabad", "Pune"], ["RAG Evaluation", "Vector Databases", "FastAPI"], ["Python", "NLP & Transformers", "SQL", "Docker"], "High growth in enterprise copilots, document intelligence, and multimodal automation."),
    ("Full Stack Developer", "CSE", 90, 18.0, ["Bengaluru", "Hyderabad", "Chennai", "Remote"], ["TypeScript", "Next.js / React", "Cloud CI/CD"], ["React.js", "TypeScript", "SQL", "Git & GitHub"], "Consistent baseline hiring across SaaS startups and product GCCs."),
    ("Data Engineer", "CSE_DS", 88, 22.0, ["Bengaluru", "Hyderabad", "Gurugram"], ["dbt", "Lakehouse Architecture", "Streaming ETL"], ["SQL", "Python", "PostgreSQL", "AWS / Cloud Fundamentals"], "Strong demand as organizations standardize analytics and AI-ready data pipelines."),
    ("Cloud & DevOps Engineer", "IT", 86, 19.5, ["Hyderabad", "Bengaluru", "Pune"], ["Terraform IaC", "Kubernetes Security", "Observability"], ["Docker", "Linux & Networking", "AWS / Cloud Fundamentals"], "Driven by cloud cost optimization and automated platform engineering."),
    ("Cybersecurity Analyst", "IT", 85, 21.0, ["Hyderabad", "Bengaluru", "Mumbai"], ["Cloud IAM", "Zero Trust", "SIEM Automation"], ["Cybersecurity Fundamentals", "Linux & Networking", "Python"], "Expanding compliance and SecOps hiring across banking, SaaS, and telecom."),
    ("VLSI Engineer", "ECE", 87, 20.0, ["Bengaluru", "Hyderabad", "Noida"], ["RISC-V Verification", "Low-Power RTL", "SystemVerilog UVM"], ["Verilog / VLSI", "C", "Linux & Networking"], "India semiconductor R&D centers actively recruit RTL design and verification graduates."),
    ("Embedded Systems Engineer", "ECE", 82, 16.5, ["Bengaluru", "Pune", "Hyderabad"], ["Automotive AUTOSAR", "Edge AI Firmware", "RTOS"], ["Embedded C", "C", "IoT & Microcontrollers"], "Strong demand across automotive electronics, 5G devices, and industrial IoT."),
    ("EV Engineer", "EEE", 84, 24.0, ["Pune", "Bengaluru", "Chennai"], ["BMS Diagnostics", "Thermal Simulation", "CAN Protocol"], ["EV Battery & Power Electronics", "MATLAB / Simulink", "Embedded C"], "Rapid expansion of domestic 2W/4W EV manufacturing and battery R&D."),
    ("Mechanical Design Engineer", "MECH", 74, 11.5, ["Pune", "Chennai", "Coimbatore"], ["DFM Automation", "CFD Thermal", "EV Enclosures"], ["SolidWorks / CAD", "ANSYS / FEA", "AutoCAD"], "Steady core demand in automotive, aerospace suppliers, and industrial equipment."),
    ("BIM Engineer", "CIVIL", 78, 15.0, ["Hyderabad", "Mumbai", "Dubai / International"], ["4D/5D Digital Twins", "Dynamo Automation", "Clash Analytics"], ["Revit / BIM", "AutoCAD", "STAAD.Pro"], "Infrastructure modernization and metro/airport EPC projects drive BIM adoption."),
]


def seed_expansion_data(db: Session) -> None:
    if db.query(CodingChallenge).count() == 0:
        for ch in CODING_CHALLENGES_SEED:
            db.add(CodingChallenge(**ch))

    if db.query(Hackathon).count() == 0:
        for h in HACKATHONS_SEED:
            db.add(
                Hackathon(
                    **h,
                    source_name=h["organizer"],
                    source_url=h["official_url"],
                    collection_date="2026-12-01",
                    last_verified_date="2026-12-03",
                    licensing_notes="Check official event page for exact rules and updated deadlines.",
                )
            )

    if db.query(CareerDemandRecord).count() == 0:
        for role, br, idx, yoy, locs, emg, jd_sk, notes in DEMAND_SEED:
            db.add(
                CareerDemandRecord(
                    career_role=role,
                    branch_code=br,
                    demand_index=idx,
                    yoy_growth_pct=yoy,
                    top_locations=locs,
                    emerging_skills=emg,
                    frequent_jd_skills=jd_sk,
                    industry_notes=notes,
                    source_name="CareerPath AI Curated Industry & JD Synthesis",
                    source_url="https://www.ncs.gov.in/",
                    collection_date="2026-12-01",
                    last_verified_date="2026-12-03",
                    data_status="estimated",
                    licensing_notes="Synthesized directional demand benchmark for career planning; not a hiring guarantee.",
                )
            )

    # Seed Team Workspace tasks/resources + Demo Passport + Daily Tasks for demo student
    team = db.query(Team).first()
    if team and db.query(TeamTask).count() == 0:
        db.add(
            TeamTask(
                team_id=team.id,
                title="Design PostgreSQL ER schema & FastAPI endpoints",
                assignee_name="Aarav Reddy",
                deadline=(date.today() + timedelta(days=5)).isoformat(),
                priority="high",
                status="in_progress",
            )
        )
        db.add(
            TeamTask(
                team_id=team.id,
                title="Build React RAG query drawer & evaluation chart",
                assignee_name="Open Contributor",
                deadline=(date.today() + timedelta(days=10)).isoformat(),
                priority="medium",
                status="todo",
            )
        )
        db.add(
            TeamResource(
                team_id=team.id,
                title="FastAPI + SQLAlchemy Architecture Guide",
                resource_type="documentation",
                url="https://fastapi.tiangolo.com/",
                added_by="Aarav Reddy",
            )
        )

    demo_user = db.query(User).filter(User.email == "student@careerpath.demo").first()
    if demo_user:
        prof = db.query(StudentProfile).filter(StudentProfile.user_id == demo_user.id).first()
        if prof:
            if not db.query(AchievementPassport).filter(AchievementPassport.student_id == prof.id).first():
                db.add(
                    AchievementPassport(
                        student_id=prof.id,
                        public_slug="aarav-reddy-cse",
                        is_public=True,
                        headline="B.Tech CSE Pre-Final Year · Full-Stack & Applied AI Builder",
                        competitions=["Smart India Hackathon College Round Finalist"],
                        milestones=["Completed 6+ core technical competencies", "Built 2 portfolio web & ML projects"],
                    )
                )
            if db.query(DailyTask).filter(DailyTask.student_id == prof.id).count() == 0:
                today = date.today().isoformat()
                tomorrow = (date.today() + timedelta(days=1)).isoformat()
                db.add(
                    DailyTask(
                        student_id=prof.id,
                        title="Solve 2 Python DSA problems in Coding Practice Arena",
                        category="Coding Practice",
                        scheduled_date=today,
                        deadline=tomorrow,
                        priority="high",
                        estimated_minutes=45,
                        is_completed=False,
                    )
                )
                db.add(
                    DailyTask(
                        student_id=prof.id,
                        title="Review SQL JOIN & Indexing concepts for backend interviews",
                        category="Skill Study",
                        scheduled_date=today,
                        deadline=tomorrow,
                        priority="medium",
                        estimated_minutes=35,
                        is_completed=False,
                    )
                )

    db.commit()
