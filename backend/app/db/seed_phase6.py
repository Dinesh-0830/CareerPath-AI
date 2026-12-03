"""Phase 6 seed data: 42+ curated engineering project blueprints (5+ per major branch)."""

from sqlalchemy.orm import Session

from app.models.career import CareerRole
from app.models.projects import Project, ProjectCareer, ProjectResource, ProjectSkill
from app.models.user import Skill


def _build_project(
    title: str,
    slug: str,
    branch_code: str,
    domain: str,
    project_type: str,
    difficulty: str,
    duration: str,
    technologies: list,
    skills: list,
    career_slugs: list,
    problem: str,
    use_case: str,
    hw_req: str = "Laptop (8GB+ RAM, 4-core CPU)",
    featured: bool = False,
):
    return {
        "title": title,
        "slug": slug,
        "branch_code": branch_code,
        "domain": domain,
        "project_type": project_type,
        "team_mode": "Individual or Team (2-4)" if project_type == "final_year" else "Individual or Pair",
        "difficulty": difficulty,
        "estimated_duration": duration,
        "thumbnail_url": f"/api/projects/illustration/{slug}.svg",
        "problem_statement": problem,
        "abstract": (
            f"{title} addresses {problem.lower()} Built for {branch_code} students in the {domain} domain "
            f"using {', '.join(technologies[:3])}, delivering measurable engineering benchmarks and portfolio documentation."
        ),
        "real_world_use_case": use_case,
        "objectives": [
            f"Design a modular {domain} architecture using {technologies[0]}",
            "Implement clean validation, error handling, and reproducible evaluation metrics",
            "Document system architecture, testing results, and deployment workflow",
        ],
        "technologies": technologies,
        "software_hardware_requirements": {
            "software": technologies + ["Git", "VS Code / IDE"],
            "hardware": hw_req,
        },
        "prerequisites": skills[:2],
        "system_architecture": f"Client/Sensor Layer -> Ingestion & Processing Engine ({technologies[0]}) -> Storage & Analytics Layer -> Interactive Dashboard / Output API",
        "database_design": "Normalized relational tables for entities, telemetry/events, model predictions/outputs, and audit timestamps.",
        "module_breakdown": [
            "Module 1: Data / Signal Acquisition & Input Validation",
            f"Module 2: Core {domain} Processing Engine",
            "Module 3: Persistence & REST / Telemetry API",
            "Module 4: Visualization Dashboard & Automated Tests",
        ],
        "implementation_steps": [
            "Set up repository structure, environment config, and core dependencies.",
            "Implement input ingestion and schema/signal validation.",
            f"Develop and benchmark the core {domain} algorithm or workflow.",
            "Connect storage, dashboard UI, and run unit + integration verification.",
        ],
        "expected_output": f"Working {title} prototype with live dashboard/CLI metrics, test report, and demo presentation.",
        "future_enhancements": [
            "Add cloud autoscaling and CI/CD pipeline",
            "Integrate real-time alerting and mobile-friendly reporting",
        ],
        "is_featured": featured,
        "skills": skills,
        "career_slugs": career_slugs,
    }


PROJECTS_BLUEPRINTS = [
    # CSE (5)
    _build_project("Scalable E-Commerce Platform", "scalable-ecommerce-platform", "CSE", "Web Development", "final_year", "intermediate", "8-10 weeks", ["React.js", "TypeScript", "FastAPI", "PostgreSQL", "Docker"], ["React.js", "TypeScript", "FastAPI", "PostgreSQL"], ["full-stack-developer", "software-developer"], "Small engineering retail teams struggle with inventory race conditions and fragmented checkout workflows.", "Multi-vendor campus & retail storefront with cart locking and order tracking.", featured=True),
    _build_project("Kanban Task & Sprint Management System", "kanban-task-management", "CSE", "Web Development", "mini", "beginner", "4-5 weeks", ["React.js", "Node.js", "PostgreSQL", "Git"], ["JavaScript", "React.js", "SQL"], ["full-stack-developer", "frontend-developer"], "Student project teams lose track of sprint deadlines and task ownership.", "Agile sprint board with role permissions, deadlines, and burndown charts."),
    _build_project("Microservices API Gateway & Rate Limiter", "microservices-api-gateway", "CSE", "Cloud", "final_year", "advanced", "8 weeks", ["Python", "FastAPI", "Docker", "PostgreSQL", "Linux"], ["FastAPI", "Docker", "System Design", "Python"], ["backend-developer", "cloud-engineer", "devops-engineer"], "Distributed services face cascading failures without centralized auth and rate limiting.", "Production gateway routing requests with token-bucket throttling and health probes."),
    _build_project("Campus Placement & Resume Portal", "campus-placement-portal", "CSE", "Web Development", "final_year", "intermediate", "6-8 weeks", ["React.js", "FastAPI", "PostgreSQL", "Python"], ["React.js", "Python", "PostgreSQL"], ["full-stack-developer", "software-developer"], "Training and placement cells manually filter hundreds of student eligibility spreadsheets.", "Automated branch/CGPA drive eligibility filtering and interview slot scheduling."),
    _build_project("GitOps CI/CD Deployment Pipeline", "gitops-cicd-pipeline", "CSE", "Cloud", "mini", "intermediate", "4 weeks", ["Docker", "GitHub Actions", "Linux", "AWS"], ["Docker", "AWS / Cloud Fundamentals", "Git & GitHub"], ["devops-engineer", "cloud-engineer"], "Manual server deployments introduce downtime and environment drift.", "Zero-downtime automated container build, test, and staged deployment workflow."),

    # CSE_DS (5)
    _build_project("Telecom Customer Churn Prediction", "customer-churn-prediction", "CSE_DS", "Data Science", "mini", "intermediate", "4-5 weeks", ["Python", "XGBoost", "Scikit-learn", "Pandas", "SQL"], ["Python", "Pandas & NumPy", "Machine Learning", "SQL"], ["data-scientist", "data-analyst"], "Subscription businesses lose revenue due to late identification of at-risk customers.", "Retention risk scoring dashboard with SHAP feature explanations.", featured=True),
    _build_project("Real-Time Credit Card Fraud Detection", "credit-card-fraud-detection", "CSE_DS", "Data Science", "final_year", "advanced", "8 weeks", ["Python", "XGBoost", "Scikit-learn", "FastAPI", "PostgreSQL"], ["Python", "Machine Learning", "SQL", "FastAPI"], ["data-scientist", "machine-learning-engineer"], "Highly imbalanced transaction streams cause high false-positive rates in rule-only fraud filters.", "Low-latency anomaly & SMOTE/class-weighted scoring API with precision-recall tuning."),
    _build_project("Multi-Store Retail Sales Forecasting", "retail-sales-forecasting", "CSE_DS", "Data Science", "mini", "intermediate", "5 weeks", ["Python", "Pandas", "Statsmodels", "Power BI"], ["Python", "Pandas & NumPy", "Power BI / Tableau"], ["data-analyst", "data-scientist"], "Inventory overstocking and stockouts reduce retail margins across seasonal demand spikes.", "Time-series demand forecasting dashboard for regional store inventory planning."),
    _build_project("Hospital Readmission Risk Analytics", "hospital-readmission-analytics", "CSE_DS", "Data Science", "final_year", "intermediate", "6-8 weeks", ["Python", "SQL", "Scikit-learn", "React.js"], ["SQL", "Python", "Machine Learning"], ["data-analyst", "data-scientist"], "Preventable 30-day patient readmissions strain clinical capacity.", "Risk stratification workbench highlighting top clinical predictors for care coordinators."),
    _build_project("Automated ETL Data Warehouse Pipeline", "automated-etl-warehouse", "CSE_DS", "Data Science", "mini", "intermediate", "4 weeks", ["Python", "PostgreSQL", "Docker", "SQL"], ["SQL", "Python", "PostgreSQL", "Docker"], ["data-engineer", "data-analyst"], "Analysts waste hours cleaning inconsistent CSV dumps before querying KPIs.", "Schema-validated ingestion pipeline transforming raw logs into star-schema warehouse tables."),

    # CSE_AIML (5)
    _build_project("AI Document Intelligence & RAG Assistant", "ai-document-rag-assistant", "CSE_AIML", "AI/ML", "final_year", "advanced", "8-10 weeks", ["Python", "PyMuPDF", "TF-IDF / Transformers", "FastAPI", "React.js"], ["Python", "NLP & Transformers", "FastAPI", "React.js"], ["ai-engineer", "nlp-engineer", "machine-learning-engineer"], "Engineers spend excessive time searching across hundreds of pages of technical manuals and PDFs.", "Grounded PDF Q&A assistant returning cited paragraph references.", featured=True),
    _build_project("Multilingual Career & Study Chatbot", "multilingual-career-chatbot", "CSE_AIML", "AI/ML", "final_year", "intermediate", "6-8 weeks", ["Python", "Scikit-learn", "FastAPI", "React.js"], ["Python", "NLP & Transformers", "Machine Learning"], ["ai-engineer", "nlp-engineer"], "Regional students lack accessible bilingual guidance in English and Telugu.", "Context-aware bilingual Q&A assistant with prompt-injection guards."),
    _build_project("Plant Leaf & Medical Image Classifier", "image-classification-cnn", "CSE_AIML", "AI/ML", "mini", "intermediate", "5 weeks", ["Python", "PyTorch", "OpenCV", "FastAPI"], ["Python", "Deep Learning", "Machine Learning"], ["machine-learning-engineer", "ai-engineer"], "Early visual screening of crop disease or diagnostic scans is slow in rural clinics.", "Transfer-learning CNN web classifier with confidence scores and Grad-CAM heatmaps."),
    _build_project("Real-Time Sign Language Gesture Translator", "sign-language-translator", "CSE_AIML", "AI/ML", "final_year", "advanced", "8 weeks", ["Python", "PyTorch", "OpenCV", "MediaPipe"], ["Python", "Deep Learning", "Machine Learning"], ["ai-engineer", "robotics-engineer"], "Communication barriers persist between sign-language users and non-signers.", "Webcam landmark pose classifier translating hand gestures to live text/speech."),
    _build_project("Semantic Resume-to-Role Matcher", "semantic-resume-matcher", "CSE_AIML", "AI/ML", "mini", "intermediate", "4 weeks", ["Python", "PyMuPDF", "Scikit-learn", "FastAPI"], ["Python", "NLP & Transformers", "FastAPI"], ["nlp-engineer", "ai-engineer"], "Keyword-only ATS filters miss semantically equivalent engineering skills.", "TF-IDF + cosine skill extraction engine ranking resume fit with gap feedback."),

    # IT (5)
    _build_project("AI Phishing URL & Email Detector", "phishing-url-detector", "IT", "Cybersecurity", "mini", "intermediate", "4-5 weeks", ["Python", "Scikit-learn", "FastAPI", "React.js"], ["Cybersecurity Fundamentals", "Python", "Machine Learning"], ["cybersecurity-analyst", "software-developer"], "Students and staff frequently fall victim to lookalike phishing links.", "Lexical & domain-feature ML classifier flagging suspicious URLs in real time.", featured=True),
    _build_project("Network Intrusion Detection System (NIDS)", "network-intrusion-detection", "IT", "Cybersecurity", "final_year", "advanced", "8 weeks", ["Python", "Scikit-learn", "Linux", "PostgreSQL"], ["Cybersecurity Fundamentals", "Linux & Networking", "Python"], ["cybersecurity-analyst", "cloud-engineer"], "Rule-based firewalls miss zero-day traffic anomalies on campus networks.", "Packet-flow classifier detecting DoS, port-scan, and brute-force traffic patterns."),
    _build_project("Zero-Trust RBAC & Audit Log Monitor", "zero-trust-audit-monitor", "IT", "Cybersecurity", "mini", "intermediate", "4 weeks", ["FastAPI", "PostgreSQL", "React.js", "JWT"], ["Cybersecurity Fundamentals", "FastAPI", "PostgreSQL"], ["cybersecurity-analyst", "backend-developer"], "Web apps often lack tamper-evident trails for privileged admin operations.", "Role-enforced API console with anomaly alerts on failed login bursts."),
    _build_project("Cloud Cost & Container Security Auditor", "cloud-container-auditor", "IT", "Cloud", "final_year", "intermediate", "6 weeks", ["Python", "Docker", "AWS", "React.js"], ["AWS / Cloud Fundamentals", "Docker", "Linux & Networking"], ["cloud-engineer", "devops-engineer"], "Misconfigured cloud buckets and bloated images expose workloads and waste budgets.", "Automated Dockerfile & cloud posture checklist scoring security compliance."),
    _build_project("Enterprise Helpdesk & SLA Ticketing App", "enterprise-sla-ticketing", "IT", "Web Development", "mini", "beginner", "4 weeks", ["React.js", "Node.js", "PostgreSQL"], ["JavaScript", "React.js", "SQL"], ["full-stack-developer", "frontend-developer"], "Campus IT labs lack transparent SLA tracking for hardware/network tickets.", "Role-based ticketing workflow with priority routing and resolution metrics."),

    # ECE (5)
    _build_project("Smart IoT Environmental & Air Quality Monitor", "smart-iot-air-monitor", "ECE", "IoT", "mini", "intermediate", "5 weeks", ["Embedded C", "ESP32", "MQTT", "FastAPI", "React.js"], ["IoT & Microcontrollers", "Embedded C", "Python"], ["iot-developer", "embedded-systems-engineer"], "Indoor campus labs lack continuous particulate and CO2 ventilation alerts.", "ESP32 sensor node streaming telemetry to a real-time threshold alert dashboard.", hw_req="ESP32 DevKit, DHT22, MQ-135 sensors, Breadboard", featured=True),
    _build_project("Embedded Edge Vision Occupancy Counter", "embedded-edge-vision", "ECE", "IoT", "final_year", "advanced", "8 weeks", ["Python", "C++", "OpenCV", "Raspberry Pi"], ["IoT & Microcontrollers", "C++", "Python"], ["embedded-systems-engineer", "robotics-engineer"], "Manual classroom occupancy tracking wastes HVAC energy.", "Edge camera inference module counting room occupancy privately without storing video.", hw_req="Raspberry Pi 4 / Jetson Nano + CSI Camera"),
    _build_project("Parameterized Verilog UART & SPI Controller", "verilog-uart-spi-controller", "ECE", "Core Engineering", "final_year", "advanced", "7 weeks", ["Verilog", "Xilinx Vivado", "ModelSim", "Linux"], ["Verilog / VLSI", "C"], ["vlsi-engineer", "embedded-systems-engineer"], "SoC peripherals require verified, synthesizable serial communication IP blocks.", "RTL Verilog UART+SPI master/slave cores with self-checking SystemVerilog testbench."),
    _build_project("Autonomous PID Line-Follower & Obstacle Robot", "pid-autonomous-robot", "ECE", "Core Engineering", "mini", "beginner", "4 weeks", ["Embedded C", "STM32 / Arduino", "PID Control"], ["Embedded C", "IoT & Microcontrollers"], ["robotics-engineer", "embedded-systems-engineer"], "Warehouse AGVs need smooth high-speed path tracking without oscillation.", "Closed-loop PID motor controller with ultrasonic obstacle avoidance.", hw_req="STM32/Arduino, IR array, L298N driver, DC motors"),
    _build_project("Wearable Fall Detection & SOS Alert Node", "wearable-fall-detector", "ECE", "IoT", "final_year", "intermediate", "6 weeks", ["Embedded C", "MPU6050 IMU", "BLE", "Python"], ["Embedded C", "IoT & Microcontrollers"], ["embedded-systems-engineer", "iot-developer"], "Elderly care requires rapid, low-power fall alerts without cloud latency.", "3-axis accelerometer threshold + orientation classifier triggering BLE/SMS alerts.", hw_req="ESP32, MPU6050 IMU sensor, LiPo battery"),

    # EEE (5)
    _build_project("Smart Energy Meter & Load Forecasting", "smart-energy-monitoring", "EEE", "IoT", "final_year", "intermediate", "6-8 weeks", ["Embedded C", "Python", "MQTT", "Recharts"], ["IoT & Microcontrollers", "Python", "MATLAB / Simulink"], ["ev-engineer", "power-systems-engineer", "iot-developer"], "Commercial buildings lack appliance-level power factor and peak load visibility.", "Real-time voltage/current/kWh telemetry with peak-tariff anomaly warnings.", hw_req="ESP32, PZEM-004T AC sensor module", featured=True),
    _build_project("EV Battery Management System (BMS) Analytics", "ev-battery-analytics", "EEE", "Core Engineering", "final_year", "advanced", "8 weeks", ["MATLAB / Simulink", "Python", "Scikit-learn", "FastAPI"], ["EV Battery & Power Electronics", "MATLAB / Simulink", "Python"], ["ev-engineer", "automotive-engineer"], "Inaccurate State-of-Charge (SoC) and thermal runaway risks limit EV reliability.", "Simulink Li-ion cell model + ML State-of-Health degradation predictor."),
    _build_project("Solar MPPT Microgrid Simulink Controller", "solar-mppt-microgrid", "EEE", "Core Engineering", "mini", "intermediate", "5 weeks", ["MATLAB / Simulink", "Power Electronics"], ["MATLAB / Simulink", "EV Battery & Power Electronics"], ["power-systems-engineer", "electrical-design-engineer"], "Irradiance fluctuations drop solar PV array conversion efficiency.", "Perturb & Observe / Incremental Conductance MPPT converter simulation with grid sync."),
    _build_project("Industrial PLC Conveyor Sorting Automation", "plc-conveyor-automation", "EEE", "Core Engineering", "mini", "intermediate", "5 weeks", ["Ladder Logic", "Siemens TIA / OpenPLC", "SCADA"], ["PLC & SCADA Automation", "IoT & Microcontrollers"], ["automation-engineer", "electrical-design-engineer"], "Manual package sorting on assembly lines creates throughput bottlenecks.", "Sensor-triggered PLC ladder logic with HMI counter and fault-stop interlocks."),
    _build_project("Substation Transformer Health Monitor", "transformer-health-monitor", "EEE", "Core Engineering", "final_year", "intermediate", "6 weeks", ["Python", "MATLAB", "XGBoost", "FastAPI"], ["MATLAB / Simulink", "Python", "Machine Learning"], ["power-systems-engineer", "automation-engineer"], "Unmonitored oil temperature and dissolved gas anomalies cause costly transformer outages.", "DGA & thermal anomaly classifier scheduling preventive maintenance."),

    # MECH (5)
    _build_project("Predictive Maintenance for CNC Bearings", "cnc-predictive-maintenance", "MECH", "AI/ML", "final_year", "intermediate", "6-8 weeks", ["Python", "XGBoost", "Pandas", "FastAPI", "React.js"], ["Python", "Machine Learning", "MATLAB / Simulink"], ["manufacturing-engineer", "mechanical-design-engineer"], "Unexpected spindle bearing failure halts CNC machining lines.", "Vibration & temperature FFT feature model predicting Remaining Useful Life (RUL).", featured=True),
    _build_project("Parametric CAD Gear Assembly Automator", "parametric-cad-automation", "MECH", "Core Engineering", "mini", "intermediate", "4 weeks", ["SolidWorks", "Python", "AutoCAD"], ["SolidWorks / CAD", "AutoCAD", "Python"], ["cad-engineer", "mechanical-design-engineer"], "Manual gear-tooth geometry drafting for custom ratios is repetitive and error-prone.", "Parametric involute spur-gear generator exporting 3D STEP and tolerance sheets."),
    _build_project("EV Battery Pack Liquid Cooling Thermal FEA", "ev-thermal-cooling-fea", "MECH", "Core Engineering", "final_year", "advanced", "8 weeks", ["SolidWorks", "ANSYS Fluent", "MATLAB"], ["SolidWorks / CAD", "ANSYS / FEA", "EV Battery & Power Electronics"], ["automotive-engineer", "ev-engineer", "mechanical-design-engineer"], "High fast-charging currents cause uneven cell temperatures in EV packs.", "CFD cold-plate channel optimization reducing peak cell temperature delta."),
    _build_project("6-DOF Robotic Arm Kinematics Simulator", "robotic-arm-kinematics", "MECH", "Core Engineering", "mini", "intermediate", "5 weeks", ["MATLAB / Simulink", "Python", "SolidWorks"], ["MATLAB / Simulink", "SolidWorks / CAD", "Python"], ["robotics-engineer", "mechanical-design-engineer"], "Pick-and-place robot paths collide without inverse kinematics verification.", "Forward & inverse kinematics trajectory planner with workspace envelope plots."),
    _build_project("Six Sigma Manufacturing Defect Vision Tracker", "six-sigma-defect-tracker", "MECH", "Data Science", "mini", "beginner", "4 weeks", ["Python", "Power BI", "SQL", "OpenCV"], ["Power BI / Tableau", "SQL", "Python"], ["manufacturing-engineer", "data-analyst"], "Shop-floor defect logs are disconnected from root-cause Pareto charts.", "Automated SPC control chart and Pareto analytics portal for QA teams."),

    # CIVIL (5)
    _build_project("AI Construction Cost & BOQ Estimator", "construction-cost-estimation", "CIVIL", "Data Science", "final_year", "intermediate", "6-8 weeks", ["Python", "Scikit-learn", "FastAPI", "React.js", "AutoCAD"], ["AutoCAD", "Python", "Revit / BIM"], ["construction-project-manager", "bim-engineer"], "Early-stage infrastructure tenders suffer from +/-25% material cost overruns.", "Parametric BOQ calculator + historical inflation-adjusted cost forecasting tool.", featured=True),
    _build_project("Structural Health Monitoring IoT Dashboard", "structural-health-monitoring", "CIVIL", "IoT", "final_year", "intermediate", "7 weeks", ["Python", "IoT Sensors", "STAAD.Pro", "React.js"], ["STAAD.Pro", "IoT & Microcontrollers", "Python"], ["structural-engineer", "iot-developer"], "Aging bridges lack continuous strain and vibration threshold monitoring.", "Telemetry dashboard plotting micro-strain & tilt against IS code safety limits.", hw_req="ESP32 + Strain Gauge / Accelerometer Demo Node"),
    _build_project("BIM 4D Clash & Schedule Coordinator", "bim-4d-clash-coordinator", "CIVIL", "Core Engineering", "mini", "intermediate", "5 weeks", ["Autodesk Revit", "AutoCAD", "Power BI"], ["Revit / BIM", "AutoCAD", "Power BI / Tableau"], ["bim-engineer", "construction-project-manager"], "MEP duct and structural beam clashes cause expensive site rework.", "Coordinated BIM clash log tracker linked to 4D weekly construction milestones."),
    _build_project("Concrete Compressive Strength ML Predictor", "concrete-strength-predictor", "CIVIL", "AI/ML", "mini", "beginner", "4 weeks", ["Python", "Scikit-learn", "Pandas", "FastAPI"], ["Python", "Machine Learning", "Pandas & NumPy"], ["structural-engineer", "data-analyst"], "28-day cylinder curing tests delay concrete mix validation on fast-track sites.", "Regression model predicting 28-day MPa from cement, slag, fly ash, and water ratio."),
    _build_project("Urban Traffic Signal Flow Optimizer", "urban-traffic-optimizer", "CIVIL", "Core Engineering", "mini", "intermediate", "5 weeks", ["Python", "OpenCV", "PostgreSQL"], ["Python", "SQL"], ["construction-project-manager", "data-analyst"], "Fixed-timer city intersections worsen peak-hour corridor congestion.", "Dynamic queue-length green-time allocation simulator for 4-way junctions."),

    # CHEM & BIOTECH (2 bonus)
    _build_project("Distillation Column Energy Optimizer", "distillation-energy-optimizer", "CHEM", "Core Engineering", "final_year", "intermediate", "6 weeks", ["Aspen Plus", "Python", "MATLAB"], ["Aspen Plus", "MATLAB / Simulink", "Python"], ["process-simulation-engineer"], "Reflux ratio over-specification wastes reboiler steam in chemical plants.", "Aspen sensitivity + Python surrogate optimizer minimizing utility energy."),
    _build_project("Genomic Sequence Variant & Motif Analyzer", "genomic-variant-analyzer", "BIOTECH", "Data Science", "final_year", "intermediate", "6 weeks", ["Python", "Biopython", "Pandas", "FastAPI"], ["Bioinformatics & Biopython", "Python", "Pandas & NumPy"], ["bioinformatics-engineer", "data-scientist"], "Biotech students need accessible tools to inspect FASTA sequences and GC-content anomalies.", "Web pipeline parsing FASTA/FASTQ sequences for motif search and ML classification."),
]


def seed_phase6_projects(db: Session) -> None:
    """Idempotently seed 42+ curated engineering projects across all B.Tech branches."""
    skill_map = {s.name: s for s in db.query(Skill).all()}
    career_map = {c.slug: c for c in db.query(CareerRole).all()}

    for p in PROJECTS_BLUEPRINTS:
        proj = db.query(Project).filter(Project.slug == p["slug"]).first()
        if not proj:
            proj = Project(
                title=p["title"],
                slug=p["slug"],
                branch_code=p["branch_code"],
                domain=p["domain"],
                project_type=p["project_type"],
                team_mode=p["team_mode"],
                difficulty=p["difficulty"],
                estimated_duration=p["estimated_duration"],
                thumbnail_url=p["thumbnail_url"],
                problem_statement=p["problem_statement"],
                abstract=p["abstract"],
                real_world_use_case=p["real_world_use_case"],
                objectives=p["objectives"],
                technologies=p["technologies"],
                software_hardware_requirements=p["software_hardware_requirements"],
                prerequisites=p["prerequisites"],
                system_architecture=p["system_architecture"],
                database_design=p["database_design"],
                module_breakdown=p["module_breakdown"],
                implementation_steps=p["implementation_steps"],
                expected_output=p["expected_output"],
                future_enhancements=p["future_enhancements"],
                is_featured=p["is_featured"],
                source_name="CareerPath AI Curated Project Library",
                source_url="https://github.com/topics/engineering-projects",
                collection_date="2026-11-24",
                last_verified_date="2026-12-01",
                data_status="seeded_demo",
                licensing_notes="Original educational project blueprints for B.Tech mini & final-year capstone work.",
            )
            db.add(proj)
            db.flush()

            db.add(
                ProjectResource(
                    project_id=proj.id,
                    title=f"{p['technologies'][0]} Official Documentation",
                    resource_type="documentation",
                    url="https://devdocs.io/",
                    is_verified=True,
                )
            )
            db.add(
                ProjectResource(
                    project_id=proj.id,
                    title="NPTEL Reference Courseware",
                    resource_type="tutorial",
                    url="https://nptel.ac.in/courses",
                    is_verified=True,
                )
            )

        for sk_name in p["skills"]:
            sk = skill_map.get(sk_name)
            if sk:
                exists = (
                    db.query(ProjectSkill)
                    .filter(ProjectSkill.project_id == proj.id, ProjectSkill.skill_id == sk.id)
                    .first()
                )
                if not exists:
                    db.add(ProjectSkill(project_id=proj.id, skill_id=sk.id))

        for c_slug in p["career_slugs"]:
            c = career_map.get(c_slug)
            if c:
                exists = (
                    db.query(ProjectCareer)
                    .filter(ProjectCareer.project_id == proj.id, ProjectCareer.career_id == c.id)
                    .first()
                )
                if not exists:
                    db.add(ProjectCareer(project_id=proj.id, career_id=c.id))

    db.commit()
