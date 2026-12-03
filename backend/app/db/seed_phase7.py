"""Phase 7 seed data: Interview Preparation Questions across Technical, HR, Coding, Aptitude, SQL, ML, Core."""

from sqlalchemy.orm import Session

from app.models.intelligence import InterviewQuestion


INTERVIEW_QUESTIONS_SEED = [
    {
        "career_role": "Software Developer",
        "category": "Coding",
        "difficulty": "medium",
        "company_tag": "Zoho / Product Startups",
        "question_text": "Explain how you would detect a cycle in a linked list in O(1) extra space and why it works.",
        "expected_key_points": ["Floyd", "slow", "fast", "two pointers", "O(1)", "O(n)"],
        "sample_answer": "Use Floyd's Tortoise and Hare two-pointer algorithm: move slow by 1 node and fast by 2 nodes. If a cycle exists, fast laps slow inside the cycle and they meet, using O(n) time and O(1) extra space.",
        "options": [
            "Floyd's slow and fast pointers (1 step vs 2 steps)",
            "Sorting all node values first",
            "Storing every node in an external SQL database",
            "Using nested loops with O(n^2) memory",
        ],
        "correct_option_index": 0,
    },
    {
        "career_role": "Full Stack Developer",
        "category": "Technical",
        "difficulty": "medium",
        "company_tag": "SaaS & Product Companies",
        "question_text": "Compare JWT stateless authentication with server-side session cookies. What security precautions are required for JWT?",
        "expected_key_points": ["stateless", "signature", "expiration", "HTTPS", "secret", "revocation"],
        "sample_answer": "JWTs store signed claims on the client allowing stateless verification across microservices, whereas session cookies store an opaque ID on the server. JWTs require short expiration, HTTPS, strong secrets, and careful handling of token revocation.",
        "options": None,
        "correct_option_index": None,
    },
    {
        "career_role": "Data Analyst",
        "category": "SQL",
        "difficulty": "medium",
        "company_tag": "TCS / Analytics Teams",
        "question_text": "What is the difference between WHERE and HAVING in SQL, and how do window functions like ROW_NUMBER() help?",
        "expected_key_points": ["WHERE", "before grouping", "HAVING", "GROUP BY", "aggregate", "ROW_NUMBER"],
        "sample_answer": "WHERE filters individual rows before GROUP BY aggregation, while HAVING filters aggregated groups after GROUP BY. Window functions like ROW_NUMBER() rank rows within partitions without collapsing rows.",
        "options": [
            "WHERE filters rows before GROUP BY; HAVING filters groups after aggregation",
            "HAVING runs before FROM",
            "WHERE can only filter numeric columns",
            "They are identical in all SQL queries",
        ],
        "correct_option_index": 0,
    },
    {
        "career_role": "Data Scientist",
        "category": "Data Science",
        "difficulty": "medium",
        "company_tag": "Analytics & FinTech",
        "question_text": "How do you prevent data leakage when preprocessing features and tuning hyperparameters?",
        "expected_key_points": ["train-test split", "pipeline", "cross-validation", "fit on train", "scaling", "leakage"],
        "sample_answer": "Always split train and test sets before any scaling, imputation, or target encoding. Wrap preprocessing inside a scikit-learn Pipeline so transformers fit only on training folds during cross-validation.",
        "options": None,
        "correct_option_index": None,
    },
    {
        "career_role": "Machine Learning Engineer",
        "category": "ML",
        "difficulty": "hard",
        "company_tag": "AI & Product Labs",
        "question_text": "Explain Precision vs Recall vs F1-score, and when you would optimize Recall over Precision.",
        "expected_key_points": ["false positives", "false negatives", "Precision", "Recall", "F1", "fraud"],
        "sample_answer": "Precision is TP/(TP+FP) and Recall is TP/(TP+FN). F1 is their harmonic mean. Prioritize Recall when missing a positive case is costly, such as medical screening or fraud/intrusion detection.",
        "options": None,
        "correct_option_index": None,
    },
    {
        "career_role": "Embedded Systems Engineer",
        "category": "Core Engineering",
        "difficulty": "medium",
        "company_tag": "Qualcomm / Tata Elxsi",
        "question_text": "Why is the `volatile` keyword critical in Embedded C for memory-mapped hardware registers and ISR flags?",
        "expected_key_points": ["compiler optimization", "register", "ISR", "interrupt", "re-read", "memory"],
        "sample_answer": "volatile tells the compiler not to cache or optimize away reads/writes to a variable because its value can change unexpectedly outside normal program flow, such as from hardware peripherals or an Interrupt Service Routine (ISR).",
        "options": [
            "Prevents compiler from caching/optimizing away hardware or ISR updates",
            "Increases CPU clock frequency automatically",
            "Allocates memory on the cloud",
            "Replaces pointers with strings",
        ],
        "correct_option_index": 0,
    },
    {
        "career_role": "VLSI Engineer",
        "category": "Core Engineering",
        "difficulty": "hard",
        "company_tag": "Semiconductor Companies",
        "question_text": "What are Setup Time and Hold Time violations in flip-flops, and how can each be fixed?",
        "expected_key_points": ["setup", "hold", "clock edge", "combinational delay", "buffer", "clock period"],
        "sample_answer": "Setup time is the minimum window data must be stable before the clock edge; hold time is after the clock edge. Setup violations are fixed by reducing combinational path delay or increasing clock period; hold violations are fixed by adding delay buffers in the data path.",
        "options": None,
        "correct_option_index": None,
    },
    {
        "career_role": "Mechanical Design Engineer",
        "category": "Core Engineering",
        "difficulty": "medium",
        "company_tag": "Tata Motors / Manufacturing",
        "question_text": "Explain Factor of Safety (FoS) and why GD&T (Geometric Dimensioning & Tolerancing) matters in mass production.",
        "expected_key_points": ["yield", "ultimate strength", "uncertainty", "tolerance", "interchangeability", "fit"],
        "sample_answer": "Factor of Safety is the ratio of material strength to maximum expected working stress to account for load and manufacturing uncertainty. GD&T defines exact allowable geometric variation so parts from different suppliers assemble reliably.",
        "options": None,
        "correct_option_index": None,
    },
    {
        "career_role": "BIM Engineer",
        "category": "Core Engineering",
        "difficulty": "medium",
        "company_tag": "L&T / EPC Firms",
        "question_text": "How does 4D/5D BIM improve construction project delivery compared to 2D CAD drafting?",
        "expected_key_points": ["clash detection", "schedule", "cost", "BOQ", "coordination", "rework"],
        "sample_answer": "BIM links intelligent 3D multidisciplinary models with schedule (4D) and cost/BOQ estimation (5D), enabling automated clash detection before site execution and minimizing expensive rework.",
        "options": None,
        "correct_option_index": None,
    },
    {
        "career_role": "Software Developer",
        "category": "Aptitude",
        "difficulty": "easy",
        "company_tag": "Campus Placement Tests",
        "question_text": "A server handles 120 requests/second. After caching reduces response latency by 25%, how many requests can 2 identical servers handle in 10 seconds at the new rate (160 req/s each)?",
        "expected_key_points": ["3200", "160", "2 servers", "10 seconds"],
        "sample_answer": "At 160 requests/second per server, 2 servers handle 320 requests/second, totaling 3,200 requests in 10 seconds.",
        "options": ["3,200 requests", "2,400 requests", "1,600 requests", "4,800 requests"],
        "correct_option_index": 0,
    },
    {
        "career_role": "Software Developer",
        "category": "HR",
        "difficulty": "easy",
        "company_tag": "All Companies",
        "question_text": "Tell me about a challenging B.Tech project bug or team disagreement and how you resolved it using the STAR method.",
        "expected_key_points": ["Situation", "Task", "Action", "Result", "metrics", "learned"],
        "sample_answer": "Structure your response using STAR: describe the Situation and Task concisely, highlight the specific engineering/communication Action you took, and quantify the Result and lesson learned.",
        "options": None,
        "correct_option_index": None,
    },
]


def seed_phase7_interviews(db: Session) -> None:
    if db.query(InterviewQuestion).count() == 0:
        for q in INTERVIEW_QUESTIONS_SEED:
            db.add(InterviewQuestion(**q))
        db.commit()
