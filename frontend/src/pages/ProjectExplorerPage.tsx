import React, { useEffect, useState } from "react";
import {
  Bookmark,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  FolderKanban,
  Pause,
  Play,
  Presentation,
  Search,
  Sparkles,
} from "lucide-react";
import { apiRequest } from "@/services/api";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, EmptyState, LoadingState, Modal } from "@/components/ui/Common";

interface ProjectItem {
  id: string;
  title: string;
  slug: string;
  branch_code: string;
  domain: string;
  project_type: "mini" | "final_year";
  team_mode: string;
  difficulty: string;
  estimated_duration: string;
  thumbnail_url: string;
  problem_statement: string;
  abstract: string;
  real_world_use_case: string;
  objectives: string[];
  technologies: string[];
  software_hardware_requirements: { software: string[]; hardware: string };
  prerequisites: string[];
  system_architecture: string;
  database_design: string;
  module_breakdown: string[];
  implementation_steps: string[];
  expected_output: string;
  future_enhancements: string[];
  is_featured: boolean;
  required_skills: string[];
  target_careers: Array<{ slug: string; title: string }>;
  resources: Array<{ title: string; resource_type: string; url: string; is_verified: boolean }>;
  missing_prerequisites: string[];
  prerequisite_courses: Array<{ id: string; title: string; provider: string; url: string }>;
  student_progress?: {
    status: string;
    progress_percent: number;
    github_repo_url?: string | null;
    presentation_outline?: { project_title: string; slides: Array<{ slide: number; heading: string; bullets: string[] }> } | null;
  } | null;
}

export const ProjectExplorerPage: React.FC = () => {
  const { user } = useAuth();
  const { showToast } = useToast();

  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [recommended, setRecommended] = useState<ProjectItem[]>([]);
  const [loading, setLoading] = useState(true);

  const [branch, setBranch] = useState("");
  const [domain, setDomain] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const [projectType, setProjectType] = useState("");
  const [search, setSearch] = useState("");

  const [slideIdx, setSlideIdx] = useState(0);
  const [autoPlay, setAutoPlay] = useState(true);
  const [activeProject, setActiveProject] = useState<ProjectItem | null>(null);
  const [outline, setOutline] = useState<{
    project_title: string;
    slides: Array<{ slide: number; heading: string; bullets: string[] }>;
  } | null>(null);
  const [evalModalOpen, setEvalModalOpen] = useState(false);
  const [evalTitle, setEvalTitle] = useState("");
  const [evalDesc, setEvalDesc] = useState("");
  const [evalDocs, setEvalDocs] = useState("");
  const [evalGithub, setEvalGithub] = useState("");
  const [evalSubmitting, setEvalSubmitting] = useState(false);
  const [evalReport, setEvalReport] = useState<{
    overall_score: number;
    inspection_notice: string;
    criteria_scores: Record<string, number>;
    strengths: string[];
    weaknesses: string[];
    improvements: string[];
    future_enhancements: string[];
  } | null>(null);

  const runProjectEvaluator = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return showToast("Sign in required", "Sign in to evaluate your project.", "info");
    setEvalSubmitting(true);
    try {
      const res = await apiRequest<typeof evalReport>("/api/prep/evaluate-project", {
        method: "POST",
        body: JSON.stringify({
          project_title: evalTitle,
          description: evalDesc,
          documentation_text: evalDocs,
          github_url: evalGithub || null,
        }),
      });
      setEvalReport(res);
      showToast("Evaluated", `Project Score: ${res?.overall_score}/100`, "success");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Evaluation failed", "error");
    } finally {
      setEvalSubmitting(false);
    }
  };

  const loadProjects = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (branch) params.set("branch", branch);
      if (domain) params.set("domain", domain);
      if (difficulty) params.set("difficulty", difficulty);
      if (projectType) params.set("project_type", projectType);
      if (search.trim()) params.set("search", search.trim());
      const res = await apiRequest<ProjectItem[]>(`/api/projects?${params.toString()}`);
      setProjects(res);
      setSlideIdx(0);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadProjects();
  }, [branch, domain, difficulty, projectType]);

  useEffect(() => {
    if (user) {
      apiRequest<ProjectItem[]>("/api/projects/recommended").then(setRecommended).catch(() => {});
    }
  }, [user]);

  const featuredSlides = projects.filter((p) => p.is_featured).length > 0
    ? projects.filter((p) => p.is_featured)
    : projects.slice(0, 6);

  useEffect(() => {
    if (!autoPlay || featuredSlides.length <= 1) return;
    const timer = setInterval(() => {
      setSlideIdx((prev) => (prev + 1) % featuredSlides.length);
    }, 5500);
    return () => clearInterval(timer);
  }, [autoPlay, featuredSlides.length]);

  const currentSlide = featuredSlides[slideIdx % Math.max(featuredSlides.length, 1)];

  const updateProgress = async (projectId: string, status: "saved" | "in_progress" | "completed", pct: number) => {
    if (!user) {
      showToast("Sign in required", "Sign in to save or track projects.", "info");
      return;
    }
    try {
      await apiRequest(`/api/projects/${projectId}/progress`, {
        method: "POST",
        body: JSON.stringify({ status, progress_percent: pct }),
      });
      showToast("Project Updated", `Marked as ${status.replace("_", " ")} (${pct}%).`, "success");
      await loadProjects();
      if (activeProject && activeProject.id === projectId) {
        setActiveProject((prev) =>
          prev ? { ...prev, student_progress: { status, progress_percent: pct } } : prev
        );
      }
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const generateOutline = async (projectId: string) => {
    if (!user) {
      showToast("Sign in required", "Sign in to generate PPT outlines.", "info");
      return;
    }
    try {
      const res = await apiRequest<typeof outline>(`/api/projects/${projectId}/presentation-outline`, {
        method: "POST",
      });
      setOutline(res);
      showToast("Presentation Outline Ready", "7-slide academic demo deck generated.", "success");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <FolderKanban className="w-6 h-6 text-brand-600" /> AI Project Idea Explorer & Slideshow
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              40+ branch-mapped project blueprints with architecture, DB schemas, prerequisite checks, and PPT outlines.
            </p>
          </div>
          <div className="flex items-center gap-2">
            {user && recommended.length > 0 && (
              <Badge variant="cyan">
                <Sparkles className="w-3.5 h-3.5 mr-1" /> {recommended.length} AI Profile Picks
              </Badge>
            )}
            <Button size="sm" onClick={() => setEvalModalOpen(true)}>
              <Sparkles className="w-4 h-4" /> AI Project Evaluator
            </Button>
          </div>
        </div>

        {/* Interactive Featured Project Carousel / Slideshow */}
        {currentSlide && (
          <div className="rounded-3xl overflow-hidden bg-gradient-to-br from-navy-950 via-navy-900 to-brand-700 text-white border border-navy-800 shadow-xl">
            <div className="grid lg:grid-cols-2 items-center">
              <div className="p-6 sm:p-8 space-y-4">
                <div className="flex flex-wrap items-center gap-2">
                  <Badge variant="cyan">{currentSlide.branch_code}</Badge>
                  <Badge variant="blue">{currentSlide.domain}</Badge>
                  <Badge variant="amber">{currentSlide.difficulty}</Badge>
                  <span className="text-xs text-slate-300 ml-auto">
                    {slideIdx + 1} / {featuredSlides.length}
                  </span>
                </div>
                <h2 className="text-2xl sm:text-3xl font-extrabold leading-tight">{currentSlide.title}</h2>
                <p className="text-sm text-slate-200 line-clamp-3">{currentSlide.abstract}</p>
                <div className="flex flex-wrap gap-1.5">
                  {currentSlide.technologies.map((tech) => (
                    <span key={tech} className="px-2.5 py-1 rounded-lg bg-white/10 text-xs text-accent-400">
                      {tech}
                    </span>
                  ))}
                </div>
                <div className="flex flex-wrap items-center gap-2 pt-2">
                  <Button
                    size="sm"
                    className="bg-accent-500 hover:bg-accent-600 text-navy-950 font-semibold"
                    onClick={() => setActiveProject(currentSlide)}
                  >
                    Inspect Full Blueprint
                  </Button>
                  <button
                    onClick={() => setSlideIdx((prev) => (prev - 1 + featuredSlides.length) % featuredSlides.length)}
                    className="p-2 rounded-xl bg-white/10 hover:bg-white/20"
                    aria-label="Previous slide"
                  >
                    <ChevronLeft className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => setAutoPlay((p) => !p)}
                    className="p-2 rounded-xl bg-white/10 hover:bg-white/20"
                    aria-label="Toggle autoplay"
                  >
                    {autoPlay ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                  </button>
                  <button
                    onClick={() => setSlideIdx((prev) => (prev + 1) % featuredSlides.length)}
                    className="p-2 rounded-xl bg-white/10 hover:bg-white/20"
                    aria-label="Next slide"
                  >
                    <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
              <div className="p-4 sm:p-6">
                <img
                  src={currentSlide.thumbnail_url}
                  alt={currentSlide.title}
                  className="w-full h-56 sm:h-64 object-cover rounded-2xl border border-white/15 shadow-lg"
                />
              </div>
            </div>
          </div>
        )}

        {/* Filters */}
        <Card className="flex flex-wrap gap-3 items-center">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && loadProjects()}
              placeholder="Search projects or technologies..."
              className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
            />
          </div>
          <select
            value={branch}
            onChange={(e) => setBranch(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">All Branches</option>
            {["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"].map((b) => (
              <option key={b} value={b}>{b}</option>
            ))}
          </select>
          <select
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">All Domains</option>
            {["AI/ML", "Data Science", "Web Development", "Cybersecurity", "Cloud", "IoT", "Core Engineering"].map((d) => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">All Difficulty</option>
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
          <select
            value={projectType}
            onChange={(e) => setProjectType(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">Mini & Final-Year</option>
            <option value="mini">Mini Project</option>
            <option value="final_year">Final-Year Capstone</option>
          </select>
          <Button size="sm" onClick={loadProjects}>Filter</Button>
        </Card>

        {/* Project Cards Grid */}
        {loading ? (
          <LoadingState message="Loading project blueprints..." />
        ) : projects.length === 0 ? (
          <EmptyState title="No projects found" description="Try broadening your branch, domain, or difficulty filters." />
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
            {projects.map((p) => (
              <Card key={p.id} className="p-0 overflow-hidden flex flex-col justify-between">
                <div>
                  <img
                    src={p.thumbnail_url}
                    alt={p.title}
                    className="w-full h-40 object-cover border-b border-slate-200 dark:border-slate-800"
                  />
                  <div className="p-5">
                    <div className="flex flex-wrap items-center gap-1.5 mb-2">
                      <Badge variant="blue">{p.branch_code}</Badge>
                      <Badge variant="cyan">{p.domain}</Badge>
                      <Badge variant="slate">{p.project_type === "final_year" ? "Final Year" : "Mini"}</Badge>
                    </div>
                    <h3 className="font-bold text-base">{p.title}</h3>
                    <p className="text-xs text-slate-600 dark:text-slate-400 mt-1 line-clamp-2">{p.problem_statement}</p>
                    <p className="text-[11px] text-slate-500 mt-2">
                      Duration: {p.estimated_duration} · {p.difficulty}
                    </p>
                    {p.student_progress && (
                      <div className="mt-2">
                        <Badge variant={p.student_progress.status === "completed" ? "green" : "amber"}>
                          {p.student_progress.status.replace("_", " ")} ({p.student_progress.progress_percent}%)
                        </Badge>
                      </div>
                    )}
                  </div>
                </div>
                <div className="px-5 pb-5 flex gap-2">
                  <Button size="sm" className="flex-1" onClick={() => setActiveProject(p)}>
                    View Details
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => updateProgress(p.id, "saved", 10)}
                    title="Save project"
                  >
                    <Bookmark className="w-4 h-4" />
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        )}

        {/* Full Project Detail Modal */}
        <Modal
          open={Boolean(activeProject)}
          title={activeProject?.title || ""}
          onClose={() => setActiveProject(null)}
        >
          {activeProject && (
            <div className="space-y-4 text-xs sm:text-sm">
              <div className="flex flex-wrap gap-1.5">
                <Badge variant="blue">{activeProject.branch_code}</Badge>
                <Badge variant="cyan">{activeProject.domain}</Badge>
                <Badge variant="slate">{activeProject.team_mode}</Badge>
                <Badge variant="amber">{activeProject.estimated_duration}</Badge>
              </div>
              <p className="text-slate-700 dark:text-slate-300">{activeProject.abstract}</p>

              {activeProject.missing_prerequisites.length > 0 && (
                <div className="p-3 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-xs space-y-1">
                  <p className="font-semibold text-amber-800 dark:text-amber-300">
                    Missing Prerequisites Detected: {activeProject.missing_prerequisites.join(", ")}
                  </p>
                  {activeProject.prerequisite_courses.length > 0 && (
                    <p>
                      Suggested Courses:{" "}
                      {activeProject.prerequisite_courses.map((c) => c.title).join(" | ")}
                    </p>
                  )}
                </div>
              )}

              <div>
                <h4 className="font-semibold mb-1">System Architecture & DB Design</h4>
                <p className="text-xs text-slate-600 dark:text-slate-400">{activeProject.system_architecture}</p>
                <p className="text-xs text-slate-500 mt-1">{activeProject.database_design}</p>
              </div>

              <div>
                <h4 className="font-semibold mb-1">Module Breakdown</h4>
                <ul className="list-disc pl-5 text-xs space-y-1 text-slate-600 dark:text-slate-400">
                  {activeProject.module_breakdown.map((m) => <li key={m}>{m}</li>)}
                </ul>
              </div>

              <div>
                <h4 className="font-semibold mb-1">Implementation Steps</h4>
                <ol className="list-decimal pl-5 text-xs space-y-1 text-slate-600 dark:text-slate-400">
                  {activeProject.implementation_steps.map((st) => <li key={st}>{st}</li>)}
                </ol>
              </div>

              <div className="text-xs">
                <strong>Hardware / Software:</strong> {activeProject.software_hardware_requirements.hardware} ·{" "}
                {activeProject.software_hardware_requirements.software.join(", ")}
              </div>

              <div className="flex flex-wrap gap-2 pt-2 border-t border-slate-200 dark:border-slate-800">
                <Button size="sm" variant="outline" onClick={() => updateProgress(activeProject.id, "in_progress", 50)}>
                  Start Building
                </Button>
                <Button size="sm" variant="secondary" onClick={() => updateProgress(activeProject.id, "completed", 100)}>
                  <CheckCircle2 className="w-4 h-4" /> Mark Completed
                </Button>
                <Button size="sm" onClick={() => generateOutline(activeProject.id)}>
                  <Presentation className="w-4 h-4" /> PPT Outline
                </Button>
              </div>
            </div>
          )}
        </Modal>

        {/* Presentation Outline Modal */}
        <Modal
          open={Boolean(outline)}
          title={outline ? `Presentation Outline — ${outline.project_title}` : ""}
          onClose={() => setOutline(null)}
        >
          {outline && (
            <div className="space-y-3">
              {outline.slides.map((s) => (
                <div key={s.slide} className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200 dark:border-slate-800">
                  <p className="text-xs font-bold text-brand-600">SLIDE {s.slide}: {s.heading}</p>
                  <ul className="list-disc pl-5 text-xs mt-1 space-y-0.5 text-slate-600 dark:text-slate-300">
                    {s.bullets.map((b) => <li key={b}>{b}</li>)}
                  </ul>
                </div>
              ))}
            </div>
          )}
        </Modal>

        {/* AI Project Evaluator Modal */}
        <Modal open={evalModalOpen} title="AI Project Evaluator" onClose={() => setEvalModalOpen(false)}>
          <form onSubmit={runProjectEvaluator} className="space-y-3 text-xs">
            <input required value={evalTitle} onChange={(e) => setEvalTitle(e.target.value)} placeholder="Project Title" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            <textarea required rows={3} value={evalDesc} onChange={(e) => setEvalDesc(e.target.value)} placeholder="Problem statement, objectives, tech stack, and implementation summary..." className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            <textarea rows={3} value={evalDocs} onChange={(e) => setEvalDocs(e.target.value)} placeholder="Documentation / README / architecture details (optional)" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            <input value={evalGithub} onChange={(e) => setEvalGithub(e.target.value)} placeholder="Public GitHub Repo URL (optional)" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            <Button type="submit" loading={evalSubmitting} className="w-full">Evaluate Project</Button>
          </form>
          {evalReport && (
            <div className="mt-4 pt-4 border-t border-slate-200 dark:border-slate-800 space-y-2 text-xs">
              <div className="flex justify-between font-bold text-sm">
                <span>Evaluation Score</span>
                <span className="text-brand-600">{evalReport.overall_score}/100</span>
              </div>
              <p className="text-[11px] text-slate-500">{evalReport.inspection_notice}</p>
              <p><strong>Strengths:</strong> {evalReport.strengths.join(" | ")}</p>
              <p><strong>Weaknesses:</strong> {evalReport.weaknesses.join(" | ")}</p>
              <p><strong>Improvements:</strong> {evalReport.improvements.join(" | ")}</p>
            </div>
          )}
        </Modal>
      </div>
    </AppShell>
  );
};
