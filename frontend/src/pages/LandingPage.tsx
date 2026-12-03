import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertCircle,
  ArrowRight,
  Bot,
  Briefcase,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Compass,
  Cpu,
  Database,
  Eraser,
  FileSearch,
  FolderKanban,
  GraduationCap,
  HelpCircle,
  Languages,
  Layers,
  MessageSquarePlus,
  Moon,
  RefreshCw,
  Send,
  Shield,
  Sparkles,
  Sun,
  Target,
  TrendingUp,
} from "lucide-react";
import { useTheme } from "@/contexts/ThemeContext";
import { useLanguage } from "@/contexts/LanguageContext";
import { useAuth } from "@/contexts/AuthContext";
import { apiRequest } from "@/services/api";
import type { Branch } from "@/types";
import { Badge, Button } from "@/components/ui/Common";

const PREVIEW_SLIDES = [
  {
    title: "AI Document Intelligence & RAG Search",
    branch: "CSE AI & ML",
    difficulty: "Advanced",
    summary: "Extract text from engineering PDFs, chunk & index vectors, and answer grounded queries with citation tracking.",
    tech: ["Python", "FastAPI", "TF-IDF / Embeddings", "React"],
  },
  {
    title: "Smart IoT Environmental & Grid Monitor",
    branch: "ECE / EEE",
    difficulty: "Intermediate",
    summary: "Telemetry dashboard for microcontroller sensor nodes with anomaly alerts and energy usage forecasting.",
    tech: ["Embedded C", "MQTT", "Python", "Recharts"],
  },
  {
    title: "Predictive Maintenance for CNC & EV Motors",
    branch: "Mechanical / EEE",
    difficulty: "Intermediate",
    summary: "Vibration & thermal time-series analysis using scikit-learn to predict bearing wear before failure.",
    tech: ["Python", "XGBoost", "Pandas", "FastAPI"],
  },
  {
    title: "BIM Cost Estimation & Structural Health Tracker",
    branch: "Civil",
    difficulty: "Intermediate",
    summary: "Material BOQ estimator and structural sensor threshold monitoring for modern infrastructure projects.",
    tech: ["Python", "Revit Data", "PostgreSQL", "React"],
  },
];

const FAQ_ITEMS = [
  {
    q: "Does CareerPath AI support non-CS branches like ECE, EEE, Mechanical, and Civil?",
    a: "Yes. Every branch — CSE, CSE DS, CSE AI & ML, IT, ECE, EEE, Mechanical, Civil, Chemical, and Biotechnology — has dedicated career roles, skill matrices, project ideas, companies, and higher-studies/PSU exam tracks.",
  },
  {
    q: "Are the match scores a guarantee of getting hired?",
    a: "No. Match scores are explainable hybrid recommendations combining branch eligibility rules, skill overlap, interest alignment, and assessment scores to guide your preparation — never employment guarantees.",
  },
  {
    q: "How are external data, salaries, and job listings handled?",
    a: "Every dataset record displays its source, verification date, and status (verified official, estimated, or seeded demo). When external APIs are unconfigured, the platform runs transparently in labeled local/demo mode.",
  },
  {
    q: "Can I use the AI Career Assistant in Telugu?",
    a: "Yes! Switch the language toggle in the header anytime between English and తెలుగు (Telugu), and chat with CareerPath AI Assistant in either language.",
  },
];

export const LandingPage: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const { language, toggleLanguage, t } = useLanguage();
  const { user } = useAuth();
  const [branches, setBranches] = useState<Branch[]>([]);
  const [slideIdx, setSlideIdx] = useState(0);
  const [openFaq, setOpenFaq] = useState<number | null>(0);
  const [aiPreviewTab, setAiPreviewTab] = useState<"en" | "te">("en");
  const [previewMsgs, setPreviewMsgs] = useState<
    Array<{
      id: string;
      sender: "user" | "assistant";
      content: string;
      sources?: Array<{ title: string; category: string; reference: string }>;
    }>
  >([]);
  const [previewInput, setPreviewInput] = useState("");
  const [previewSending, setPreviewSending] = useState(false);
  const [previewConvId, setPreviewConvId] = useState<string | null>(null);
  const [previewError, setPreviewError] = useState<{ text: string; message: string } | null>(null);
  const [previewValidation, setPreviewValidation] = useState<string | null>(null);
  const previewEndRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (previewMsgs.length > 0 || previewSending) {
      previewEndRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }, [previewMsgs, previewSending]);

  const sendPreviewChat = async (customText?: string, isRetry = false) => {
    const content = (customText ?? previewInput).trim();
    if (!content) {
      setPreviewValidation(
        aiPreviewTab === "te"
          ? "దయచేసి ముందుగా మీ కెరీర్ ప్రశ్నను టైప్ చేయండి."
          : "Please type a career question first."
      );
      return;
    }
    if (previewSending) return;
    setPreviewValidation(null);
    setPreviewError(null);
    setPreviewSending(true);

    if (!isRetry) {
      setPreviewMsgs((prev) => [...prev, { id: `pv-u-${Date.now()}`, sender: "user", content }]);
      if (!customText) setPreviewInput("");
    }

    try {
      if (user) {
        const res = await apiRequest<{
          conversation_id: string;
          reply: {
            id: string;
            sender: "assistant";
            content: string;
            sources?: Array<{ title: string; category: string; reference: string }>;
          };
        }>("/api/assistant/chat", {
          method: "POST",
          body: JSON.stringify({
            message: content,
            conversation_id: previewConvId,
            language: aiPreviewTab,
          }),
        });
        setPreviewConvId(res.conversation_id);
        setPreviewMsgs((prev) => [...prev, res.reply]);
      } else {
        const historyPayload = previewMsgs.slice(-6).map((m) => ({
          sender: m.sender,
          content: m.content,
        }));
        const res = await apiRequest<{
          reply: {
            id: string;
            sender: "assistant";
            content: string;
            sources?: Array<{ title: string; category: string; reference: string }>;
          };
        }>("/api/assistant/preview-chat", {
          method: "POST",
          body: JSON.stringify({
            message: content,
            language: "auto",
            history: historyPayload,
          }),
        });
        setPreviewMsgs((prev) => [...prev, res.reply]);
      }
    } catch (err) {
      setPreviewError({
        text: content,
        message: err instanceof Error ? err.message : "Could not reach CareerPath AI server.",
      });
    } finally {
      setPreviewSending(false);
    }
  };

  useEffect(() => {
    apiRequest<Branch[]>("/api/branches")
      .then((data) => setBranches(data))
      .catch(() => {
        // landing stays functional even before backend starts
      });
  }, []);

  const currentSlide = PREVIEW_SLIDES[slideIdx];

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-navy-950 text-slate-900 dark:text-slate-100">
      {/* Top Bar */}
      <header className="sticky top-0 z-40 glass-nav">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-600 to-accent-500 flex items-center justify-center font-bold text-white shadow">
              CP
            </div>
            <span className="font-bold text-lg tracking-tight text-navy-900 dark:text-white">
              CareerPath AI
            </span>
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600 dark:text-slate-300">
            <a href="#how-it-works" className="hover:text-brand-600 dark:hover:text-accent-400">How It Works</a>
            <a href="#categories" className="hover:text-brand-600 dark:hover:text-accent-400">Branches</a>
            <a href="#features" className="hover:text-brand-600 dark:hover:text-accent-400">Features</a>
            <a href="#projects-preview" className="hover:text-brand-600 dark:hover:text-accent-400">Projects</a>
            <a href="#faq" className="hover:text-brand-600 dark:hover:text-accent-400">FAQ</a>
          </nav>

          <div className="flex items-center gap-2">
            <button
              onClick={toggleLanguage}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-medium hover:bg-slate-100 dark:hover:bg-navy-800"
            >
              <Languages className="w-4 h-4 text-brand-600 dark:text-accent-400" />
              <span>{language === "en" ? "తెలుగు" : "English"}</span>
            </button>
            <button
              onClick={toggleTheme}
              className="p-2 rounded-xl border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-navy-800"
              aria-label="Toggle theme"
            >
              {theme === "dark" ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4" />}
            </button>
            {user ? (
              <Link to="/dashboard">
                <Button size="sm">Open Dashboard</Button>
              </Link>
            ) : (
              <>
                <Link to="/login" className="hidden sm:inline-block">
                  <Button variant="outline" size="sm">{t("login")}</Button>
                </Link>
                <Link to="/register">
                  <Button size="sm">{t("register")}</Button>
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-navy-950 via-navy-900 to-brand-700 text-white py-20 px-4 sm:px-6">
        <div className="max-w-7xl mx-auto grid lg:grid-cols-2 gap-12 items-center">
          <div>
            <Badge variant="cyan" className="mb-4 bg-accent-500/15 text-accent-400 border-accent-400/30">
              Built for All 10+ B.Tech Engineering Branches
            </Badge>
            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight">
              {t("hero_title")}
            </h1>
            <p className="mt-5 text-base sm:text-lg text-slate-300 leading-relaxed max-w-xl">
              {t("hero_subtitle")}
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link to={user ? "/assessment" : "/register"}>
                <Button size="lg" className="bg-accent-500 hover:bg-accent-600 text-navy-950 font-semibold">
                  {t("take_assessment")}
                  <ArrowRight className="w-4 h-4" />
                </Button>
              </Link>
              <Link to="/careers">
                <Button
                  size="lg"
                  variant="outline"
                  className="border-white/25 bg-white/10 text-white hover:bg-white/20"
                >
                  {t("explore_careers")}
                </Button>
              </Link>
            </div>
            <div className="mt-8 flex flex-wrap items-center gap-6 text-xs sm:text-sm text-slate-300">
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-accent-400" /> Explainable Hybrid AI Engine
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-accent-400" /> ATS Resume Analyzer
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-accent-400" /> English & తెలుగు Support
              </span>
            </div>
          </div>

          {/* Hero Preview Card */}
          <div className="bg-navy-800/70 backdrop-blur border border-white/10 rounded-3xl p-6 shadow-2xl">
            <div className="flex items-center justify-between mb-4">
              <span className="text-xs font-semibold uppercase tracking-wider text-accent-400">
                Sample Hybrid Recommendation Snapshot
              </span>
              <Badge variant="amber">Demo Preview</Badge>
            </div>
            <div className="space-y-3">
              {[
                { role: "Full Stack Developer", score: "88% Fit", reason: "Matches CSE + Python/JS + Web Projects" },
                { role: "Machine Learning Engineer", score: "81% Fit", reason: "Matches Python/SQL + Strong Analytical Score" },
                { role: "Cloud & DevOps Engineer", score: "74% Fit", reason: "Recommended next: Docker & Linux fundamentals" },
              ].map((item) => (
                <div key={item.role} className="p-4 rounded-2xl bg-navy-950/70 border border-white/10">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-white">{item.role}</span>
                    <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-brand-600/30 text-accent-400">
                      {item.score}
                    </span>
                  </div>
                  <p className="text-xs text-slate-300 mt-1">{item.reason}</p>
                </div>
              ))}
            </div>
            <p className="text-[11px] text-slate-400 mt-4">
              Note: Match scores reflect skill/branch alignment, not employment probability guarantees.
            </p>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-16 px-4 sm:px-6 max-w-7xl mx-auto">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <Badge variant="blue">4-Step Career Navigation</Badge>
          <h2 className="text-2xl sm:text-3xl font-bold mt-3 text-navy-900 dark:text-white">
            How CareerPath AI Works
          </h2>
          <p className="text-slate-600 dark:text-slate-400 mt-2 text-sm sm:text-base">
            From branch onboarding to interview readiness, every recommendation is transparent and actionable.
          </p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {[
            { step: "01", title: "Build Student Profile", desc: "Select your B.Tech branch, year, skills, interests, and career goals.", icon: Compass },
            { step: "02", title: "Take AI Assessment", desc: "Evaluate technical interests, problem-solving, aptitude, and work style.", icon: Target },
            { step: "03", title: "Hybrid AI Matching", desc: "Rules + ML similarity + RAG explain your best-fit roles and skill gaps.", icon: Sparkles },
            { step: "04", title: "Execute Roadmap", desc: "Follow courses, build guided projects, pass mock interviews, and apply.", icon: TrendingUp },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.step} className="card-surface p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-10 h-10 rounded-xl bg-brand-50 dark:bg-brand-950/60 text-brand-600 dark:text-accent-400 flex items-center justify-center">
                    <Icon className="w-5 h-5" />
                  </div>
                  <span className="text-xs font-bold text-slate-400">{item.step}</span>
                </div>
                <h3 className="font-semibold text-base text-slate-900 dark:text-white">{item.title}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-1.5">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Career Categories / Branches */}
      <section id="categories" className="py-16 px-4 sm:px-6 bg-white dark:bg-navy-900/50 border-y border-slate-200 dark:border-slate-800">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-10">
            <div>
              <Badge variant="cyan">Engineering Branches</Badge>
              <h2 className="text-2xl sm:text-3xl font-bold mt-3 text-navy-900 dark:text-white">
                Explore Paths Across Every B.Tech Branch
              </h2>
            </div>
            <Link to="/careers">
              <Button variant="outline" size="sm">View All Careers</Button>
            </Link>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4">
            {(branches.length > 0
              ? branches
              : [
                  { id: "1", code: "CSE", short_name: "CSE", name: "Computer Science", core_focus: "Software, Cloud & Security", description: "", is_active: true },
                  { id: "2", code: "CSE_DS", short_name: "CSE Data Science", name: "Data Science", core_focus: "Analytics & Data Engineering", description: "", is_active: true },
                  { id: "3", code: "CSE_AIML", short_name: "CSE AI & ML", name: "AI & ML", core_focus: "Deep Learning & NLP", description: "", is_active: true },
                  { id: "4", code: "ECE", short_name: "ECE", name: "Electronics & Comm", core_focus: "VLSI, Embedded & IoT", description: "", is_active: true },
                  { id: "5", code: "MECH", short_name: "Mechanical", name: "Mechanical Engg", core_focus: "CAD, Robotics & Automotive", description: "", is_active: true },
                ]
            ).map((b) => (
              <Link
                key={b.id}
                to={`/careers?branch=${b.code}`}
                className="p-4 rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-navy-900 hover:border-brand-500 transition-colors"
              >
                <span className="text-xs font-bold text-brand-600 dark:text-accent-400">{b.code}</span>
                <h3 className="font-semibold text-sm text-slate-900 dark:text-white mt-1">{b.short_name}</h3>
                <p className="text-xs text-slate-600 dark:text-slate-400 mt-1 line-clamp-2">{b.core_focus}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Platform Features */}
      <section id="features" className="py-16 px-4 sm:px-6 max-w-7xl mx-auto">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <Badge variant="blue">Full-Stack Modules</Badge>
          <h2 className="text-2xl sm:text-3xl font-bold mt-3 text-navy-900 dark:text-white">
            Everything Needed for Placement & Higher Studies
          </h2>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {[
            { icon: Cpu, title: "Hybrid AI + ML Recommendations", desc: "Weighted rule eligibility + TF-IDF & ML ranking + grounded RAG explanations." },
            { icon: Layers, title: "Skill Gap & Learning Navigator", desc: "Radar comparisons, missing skills priority, and curated NPTEL/freeCodeCamp/Coursera links." },
            { icon: FolderKanban, title: "Project Idea Explorer & Slideshow", desc: "50+ branch-mapped project blueprints with architecture, DB schema, and PPT outlines." },
            { icon: FileSearch, title: "AI Resume Analyzer", desc: "Secure PDF extraction via PyMuPDF, ATS checks, and role-specific skill gap reports." },
            { icon: Briefcase, title: "Companies, Salaries & Jobs", desc: "Domestic/international salary bands, hiring workflows, and application tracking." },
            { icon: GraduationCap, title: "Higher Studies, GATE & Govt Jobs", desc: "M.Tech, MS, MBA, GATE, PSU, UPSC, and SSC tracks with official notification links." },
          ].map((f) => {
            const Icon = f.icon;
            return (
              <div key={f.title} className="card-surface p-6 hover:shadow-md transition-shadow">
                <Icon className="w-6 h-6 text-brand-600 dark:text-accent-400 mb-3" />
                <h3 className="font-semibold text-base text-slate-900 dark:text-white">{f.title}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-400 mt-1.5">{f.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Project Slideshow Preview */}
      <section id="projects-preview" className="py-16 px-4 sm:px-6 bg-navy-900 text-white">
        <div className="max-w-5xl mx-auto">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
            <div>
              <Badge variant="cyan">Interactive Project Slideshow</Badge>
              <h2 className="text-2xl sm:text-3xl font-bold mt-2">
                Curated Engineering Project Blueprints
              </h2>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setSlideIdx((prev) => (prev - 1 + PREVIEW_SLIDES.length) % PREVIEW_SLIDES.length)}
                className="p-2.5 rounded-xl bg-navy-800 hover:bg-navy-700 border border-white/10"
                aria-label="Previous project"
              >
                <ChevronLeft className="w-5 h-5" />
              </button>
              <button
                onClick={() => setSlideIdx((prev) => (prev + 1) % PREVIEW_SLIDES.length)}
                className="p-2.5 rounded-xl bg-navy-800 hover:bg-navy-700 border border-white/10"
                aria-label="Next project"
              >
                <ChevronRight className="w-5 h-5" />
              </button>
            </div>
          </div>

          <div className="rounded-3xl bg-navy-800 border border-white/10 p-6 sm:p-8">
            <div className="flex flex-wrap items-center gap-2 mb-3">
              <Badge variant="cyan">{currentSlide.branch}</Badge>
              <Badge variant="blue">{currentSlide.difficulty}</Badge>
              <span className="text-xs text-slate-400 ml-auto">
                Slide {slideIdx + 1} of {PREVIEW_SLIDES.length}
              </span>
            </div>
            <h3 className="text-xl sm:text-2xl font-bold">{currentSlide.title}</h3>
            <p className="text-slate-300 mt-2 text-sm sm:text-base">{currentSlide.summary}</p>
            <div className="flex flex-wrap gap-2 mt-5">
              {currentSlide.tech.map((tech) => (
                <span key={tech} className="px-3 py-1 rounded-lg bg-navy-950/70 text-xs text-accent-400 border border-white/10">
                  {tech}
                </span>
              ))}
            </div>
            <div className="mt-6 flex items-center justify-between">
              <div className="flex gap-1.5">
                {PREVIEW_SLIDES.map((_, i) => (
                  <button
                    key={i}
                    onClick={() => setSlideIdx(i)}
                    className={`h-2 rounded-full transition-all ${i === slideIdx ? "w-7 bg-accent-400" : "w-2 bg-white/25"}`}
                    aria-label={`Go to slide ${i + 1}`}
                  />
                ))}
              </div>
              <Link to="/projects">
                <Button size="sm" className="bg-accent-500 hover:bg-accent-600 text-navy-950 font-semibold">
                  Open Full Project Explorer
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* AI Assistant Interactive Chat */}
      <section id="ai-preview" className="py-16 px-4 sm:px-6 max-w-7xl mx-auto grid lg:grid-cols-2 gap-10 items-start">
        <div>
          <Badge variant="blue">Bilingual RAG Assistant</Badge>
          <h2 className="text-2xl sm:text-3xl font-bold mt-3 text-navy-900 dark:text-white">
            Meet CareerPath AI Assistant (English & తెలుగు)
          </h2>
          <p className="text-slate-600 dark:text-slate-400 mt-3 text-sm sm:text-base">
            Ask branch-specific career questions, roadmaps, courses, projects, interview prep, salaries, or GATE guidance — grounded in curated career data with real follow-up memory and transparent source citations.
          </p>
          <div className="mt-5 flex flex-wrap gap-2">
            <Button
              size="sm"
              variant={aiPreviewTab === "en" ? "primary" : "outline"}
              onClick={() => setAiPreviewTab("en")}
            >
              English Prompts
            </Button>
            <Button
              size="sm"
              variant={aiPreviewTab === "te" ? "primary" : "outline"}
              onClick={() => setAiPreviewTab("te")}
            >
              తెలుగు ప్రశ్నలు
            </Button>
            <Link to={user ? "/assistant" : "/login"}>
              <Button size="sm" variant="secondary">
                Open Full Personal Assistant <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
          </div>
          <div className="mt-5 space-y-2">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              {aiPreviewTab === "te" ? "నమూనా ప్రశ్నలను ప్రయత్నించండి:" : "Try a Real Question Right Here:"}
            </p>
            <div className="flex flex-wrap gap-2">
              {(aiPreviewTab === "te"
                ? [
                    "నేను 3వ సంవత్సరం ECE చదువుతున్నాను, నాకు C మరియు Python వచ్చు. నాకు ఏ కెరీర్‌లు సరిపోతాయి?",
                    "ముందుగా ఏమి నేర్చుకోవాలి?",
                    "Data Science కి ఏ ప్రాజెక్టులు చేయాలి?",
                  ]
                : [
                    "I am a 3rd-year ECE student. I know C and Python. What career is suitable for me?",
                    "What should I learn first?",
                    "Best career options and projects for Mechanical Engineering?",
                  ]
              ).map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  disabled={previewSending}
                  onClick={() => void sendPreviewChat(prompt)}
                  className="text-left px-3 py-1.5 rounded-xl bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-700 text-xs hover:border-brand-500 transition-colors"
                >
                  <Sparkles className="w-3 h-3 inline mr-1 text-brand-600" />
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="card-surface p-0 overflow-hidden flex flex-col h-[460px]">
          <div className="px-4 py-3 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between bg-white dark:bg-navy-900">
            <div className="flex items-center gap-2 text-sm font-semibold text-brand-600 dark:text-accent-400">
              <Bot className="w-5 h-5" />
              <span>CareerPath AI Assistant</span>
            </div>
            <div className="flex items-center gap-1.5">
              <Button
                size="sm"
                variant="ghost"
                disabled={previewMsgs.length === 0 || previewSending}
                onClick={() => {
                  setPreviewMsgs([]);
                  setPreviewError(null);
                  setPreviewConvId(null);
                }}
              >
                <Eraser className="w-3.5 h-3.5" /> Clear
              </Button>
              <Button
                size="sm"
                variant="outline"
                disabled={previewSending}
                onClick={() => {
                  setPreviewMsgs([]);
                  setPreviewError(null);
                  setPreviewConvId(null);
                }}
              >
                <MessageSquarePlus className="w-3.5 h-3.5" /> New Chat
              </Button>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-3">
            {previewMsgs.length === 0 && !previewSending && (
              <div className="space-y-3 text-xs sm:text-sm text-slate-600 dark:text-slate-300">
                <div className="p-3 rounded-xl bg-slate-100 dark:bg-navy-800">
                  {aiPreviewTab === "en"
                    ? "Example Student: I am in 3rd-year ECE and know C and Python. Which roles fit me?"
                    : "ఉదాహరణ విద్యార్థి: నేను 3వ సంవత్సరం ECE చదువుతున్నాను, నాకు C మరియు Python వచ్చు. నాకు ఏ కెరీర్‌లు సరిపోతాయి?"}
                </div>
                <div className="p-3 rounded-xl bg-brand-50 dark:bg-brand-950/40 border border-brand-200 dark:border-brand-800">
                  {aiPreviewTab === "en"
                    ? "Click any prompt on the left or type your own career question below to chat live with CareerPath AI."
                    : "ఎడమవైపు ఉన్న ప్రశ్నపై క్లిక్ చేయండి లేదా కింద మీ స్వంత ప్రశ్నను టైప్ చేసి CareerPath AI తో లైవ్ చాట్ చేయండి."}
                </div>
              </div>
            )}

            {previewMsgs.map((m) => (
              <div key={m.id} className={`flex ${m.sender === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[85%] rounded-2xl p-3 text-xs sm:text-sm whitespace-pre-line ${
                    m.sender === "user"
                      ? "bg-brand-600 text-white rounded-br-sm"
                      : "bg-slate-100 dark:bg-navy-800 text-slate-800 dark:text-slate-100 rounded-bl-sm"
                  }`}
                >
                  <p>{m.content}</p>
                  {m.sources && m.sources.length > 0 && (
                    <p className="mt-2 pt-1.5 border-t border-slate-200 dark:border-slate-700 text-[11px] opacity-80">
                      Sources: {m.sources.map((s) => s.title).join(", ")}
                    </p>
                  )}
                </div>
              </div>
            ))}

            {previewSending && (
              <div className="flex justify-start">
                <div className="rounded-2xl px-3.5 py-2.5 bg-slate-100 dark:bg-navy-800 text-xs text-slate-500 flex items-center gap-2">
                  <span className="flex gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-brand-500 animate-bounce [animation-delay:-0.3s]" />
                    <span className="w-1.5 h-1.5 rounded-full bg-brand-500 animate-bounce [animation-delay:-0.15s]" />
                    <span className="w-1.5 h-1.5 rounded-full bg-brand-500 animate-bounce" />
                  </span>
                  <span>Generating grounded answer...</span>
                </div>
              </div>
            )}

            {previewError && !previewSending && (
              <div className="p-2.5 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 flex items-center justify-between gap-2 text-xs text-rose-700 dark:text-rose-300">
                <span className="flex items-center gap-1.5">
                  <AlertCircle className="w-4 h-4 shrink-0" />
                  {previewError.message}
                </span>
                <Button size="sm" variant="outline" onClick={() => void sendPreviewChat(previewError.text, true)}>
                  <RefreshCw className="w-3 h-3" /> Retry
                </Button>
              </div>
            )}

            <div ref={previewEndRef} />
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              void sendPreviewChat();
            }}
            className="p-3 border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-navy-900 space-y-1"
          >
            {previewValidation && (
              <p className="text-xs text-rose-600 dark:text-rose-400">{previewValidation}</p>
            )}
            <div className="flex gap-2">
              <input
                value={previewInput}
                onChange={(e) => {
                  setPreviewInput(e.target.value);
                  if (previewValidation) setPreviewValidation(null);
                }}
                placeholder={
                  aiPreviewTab === "te"
                    ? "తెలుగు లేదా ఇంగ్లీష్ లో అడగండి... (Enter)"
                    : "Ask about any B.Tech branch, skills, roadmap, or projects... (Enter)"
                }
                className="flex-1 px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-navy-950 text-xs sm:text-sm outline-none focus:ring-2 focus:ring-brand-500"
              />
              <Button type="submit" size="sm" loading={previewSending}>
                <Send className="w-4 h-4" /> Send
              </Button>
            </div>
          </form>
        </div>
      </section>

      {/* Sample Testimonials */}
      <section className="py-16 px-4 sm:px-6 bg-white dark:bg-navy-900/50 border-y border-slate-200 dark:border-slate-800">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-8">
            <div>
              <Badge variant="amber">Sample Student Stories (Demo Content)</Badge>
              <h2 className="text-2xl font-bold mt-2 text-navy-900 dark:text-white">
                How B.Tech Students Use CareerPath AI
              </h2>
            </div>
          </div>
          <div className="grid md:grid-cols-3 gap-5">
            {[
              {
                name: "Sravani K. (Sample — CSE 3rd Year)",
                quote: "The Skill Gap Radar highlighted my missing Docker and SQL indexing topics before placement season.",
              },
              {
                name: "Karthik R. (Sample — ECE Final Year)",
                quote: "Helped me compare Embedded Systems vs VLSI and pick an STM32 final-year project with full module steps.",
              },
              {
                name: "Niharika M. (Sample — Mechanical 3rd Year)",
                quote: "Having Telugu explanations in the AI Assistant alongside GATE & CAD Engineer roadmaps made planning super clear.",
              },
            ].map((item) => (
              <div key={item.name} className="card-surface p-6">
                <p className="text-sm text-slate-700 dark:text-slate-300 italic">"{item.quote}"</p>
                <p className="text-xs font-semibold text-brand-600 dark:text-accent-400 mt-4">{item.name}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="py-16 px-4 sm:px-6 max-w-4xl mx-auto">
        <div className="text-center mb-10">
          <HelpCircle className="w-8 h-8 text-brand-600 mx-auto mb-2" />
          <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 dark:text-white">
            Frequently Asked Questions
          </h2>
        </div>
        <div className="space-y-3">
          {FAQ_ITEMS.map((item, i) => (
            <div key={item.q} className="card-surface p-5">
              <button
                onClick={() => setOpenFaq(openFaq === i ? null : i)}
                className="w-full flex items-center justify-between text-left font-semibold text-slate-900 dark:text-white"
              >
                <span>{item.q}</span>
                <span className="text-brand-600 ml-4">{openFaq === i ? "−" : "+"}</span>
              </button>
              {openFaq === i && (
                <p className="mt-3 text-sm text-slate-600 dark:text-slate-400 leading-relaxed">{item.a}</p>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* CTA + Footer */}
      <section className="py-14 px-4 sm:px-6 bg-gradient-to-r from-navy-900 to-brand-700 text-white text-center">
        <div className="max-w-3xl mx-auto">
          <h2 className="text-2xl sm:text-3xl font-bold">Ready to Map Your B.Tech Career?</h2>
          <p className="text-slate-200 mt-2 text-sm sm:text-base">
            Create your free student account or sign in with the demo credentials to explore every module.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <Link to="/register">
              <Button size="lg" className="bg-accent-500 hover:bg-accent-600 text-navy-950 font-semibold">
                Create Free Account
              </Button>
            </Link>
            <Link to="/login">
              <Button size="lg" variant="outline" className="border-white/30 bg-white/10 text-white hover:bg-white/20">
                Try Demo Login
              </Button>
            </Link>
          </div>
        </div>
      </section>

      <footer className="bg-navy-950 text-slate-400 py-8 px-4 sm:px-6 text-xs border-t border-navy-800">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <Shield className="w-4 h-4 text-accent-400" />
            <span>CareerPath AI — Final-Year B.Tech Full-Stack & AI/ML Platform</span>
          </div>
          <p className="text-center sm:text-right">{t("demo_banner")}</p>
        </div>
      </footer>
    </div>
  );
};
