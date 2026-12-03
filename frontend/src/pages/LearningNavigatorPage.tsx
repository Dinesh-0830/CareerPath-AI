import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  AlertCircle,
  BookOpen,
  Calendar,
  CalendarCheck2,
  CheckCircle2,
  Circle,
  ExternalLink,
  Map,
  RefreshCw,
  Search,
  Sparkles,
} from "lucide-react";
import { apiRequest } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, EmptyState, LoadingState } from "@/components/ui/Common";

interface CourseItem {
  id: string;
  title: string;
  provider: string;
  instructor_or_org: string;
  description: string;
  level: string;
  is_free: boolean;
  duration_hours: number;
  topics: string[];
  url: string;
  progress?: { status: string; progress_percent: number } | null;
}

interface RoadmapStepItem {
  id: string;
  step_order: number;
  level: string;
  title: string;
  description: string;
  topics: string[];
  mini_project_idea?: string | null;
  estimated_hours: number;
  is_completed: boolean;
}

interface RoadmapItem {
  id: string;
  title: string;
  description: string;
  estimated_weeks: number;
  is_template: boolean;
  completion_pct: number;
  steps: RoadmapStepItem[];
}

interface DailyTaskItem {
  id: string;
  title: string;
  category: string;
  scheduled_date: string;
  deadline?: string | null;
  priority: string;
  estimated_minutes: number;
  is_completed: boolean;
  rescheduled_count: number;
}

const PROVIDERS = ["", "NPTEL", "SWAYAM", "freeCodeCamp", "Coursera", "edX", "YouTube", "Official Docs", "NASSCOM FutureSkills"];

export const LearningNavigatorPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const { showToast } = useToast();
  const [tab, setTab] = useState<"courses" | "roadmap" | "daily_planner" | "difficulty">(
    searchParams.get("career") ? "roadmap" : "courses"
  );

  const [courses, setCourses] = useState<CourseItem[]>([]);
  const [provider, setProvider] = useState("");
  const [level, setLevel] = useState("");
  const [freeFilter, setFreeFilter] = useState<string>("");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  const [careers, setCareers] = useState<Array<{ slug: string; title: string }>>([]);
  const [selectedCareer, setSelectedCareer] = useState(searchParams.get("career") || "full-stack-developer");
  const [horizonMonths, setHorizonMonths] = useState<3 | 6 | 12>(6);
  const [roadmaps, setRoadmaps] = useState<RoadmapItem[]>([]);
  const [generatedHorizon, setGeneratedHorizon] = useState<{
    title: string;
    internship_prep: string;
    interview_prep: string;
    certifications: string[];
    weekly_tasks: Array<{ week: number; task: string; due_date: string }>;
  } | null>(null);

  // Smart Daily Planner state
  const [tasks, setTasks] = useState<DailyTaskItem[]>([]);
  const [overdueCount, setOverdueCount] = useState(0);
  const [newTaskTitle, setNewTaskTitle] = useState("");
  const [newTaskDate, setNewTaskDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [newTaskPriority, setNewTaskPriority] = useState<"low" | "medium" | "high">("medium");

  // Learning Difficulty Detector state
  const [difficultyData, setDifficultyData] = useState<{
    detected_difficulties_count: number;
    status_message: string;
    difficult_topics: Array<{ topic: string; repeated_gap_count: number; severity: string; simpler_explanation: string; suggested_practice: string }>;
    revision_schedule: Array<{ day: string; topic: string; duration_minutes: number; activity: string }>;
  } | null>(null);

  const loadCourses = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (provider) params.set("provider", provider);
      if (level) params.set("level", level);
      if (freeFilter === "free") params.set("is_free", "true");
      if (freeFilter === "paid") params.set("is_free", "false");
      if (search.trim()) params.set("search", search.trim());
      const res = await apiRequest<CourseItem[]>(`/api/courses?${params.toString()}`);
      setCourses(res);
    } finally {
      setLoading(false);
    }
  };

  const loadPlannerAndDifficulty = async () => {
    const [pl, df] = await Promise.all([
      apiRequest<{ overdue_count: number; tasks: DailyTaskItem[] }>("/api/student-services/planner/tasks").catch(() => ({ overdue_count: 0, tasks: [] })),
      apiRequest<typeof difficultyData>("/api/prep/learning-difficulty").catch(() => null),
    ]);
    setTasks(pl.tasks);
    setOverdueCount(pl.overdue_count);
    setDifficultyData(df);
  };

  useEffect(() => {
    void loadCourses();
  }, [provider, level, freeFilter]);

  useEffect(() => {
    Promise.all([
      apiRequest<{ items: Array<{ slug: string; title: string }> }>("/api/careers?page_size=50"),
      apiRequest<RoadmapItem[]>(`/api/roadmaps?career_slug=${encodeURIComponent(selectedCareer)}`).catch(() => []),
    ]).then(([cRes, rmRes]) => {
      setCareers(cRes.items);
      setRoadmaps(rmRes);
    });
  }, [selectedCareer]);

  useEffect(() => {
    void loadPlannerAndDifficulty();
  }, []);

  const updateProgress = async (courseId: string, status: "in_progress" | "completed", pct: number) => {
    await apiRequest("/api/courses/progress", {
      method: "POST",
      body: JSON.stringify({ course_id: courseId, status, progress_percent: pct, hours_logged: pct === 100 ? 15 : 4 }),
    });
    showToast("Progress Updated", `Course marked as ${status.replace("_", " ")}.`, "success");
    await loadCourses();
  };

  const generateHorizonRoadmap = async () => {
    try {
      const res = await apiRequest<typeof generatedHorizon>("/api/intelligence/roadmap-generator", {
        method: "POST",
        body: JSON.stringify({ career_slug: selectedCareer, horizon_months: horizonMonths }),
      });
      setGeneratedHorizon(res);
      const rmRes = await apiRequest<RoadmapItem[]>(`/api/roadmaps?career_slug=${encodeURIComponent(selectedCareer)}`);
      setRoadmaps(rmRes);
      showToast("Roadmap Generated", `${horizonMonths}-month adaptive roadmap saved.`, "success");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const toggleStep = async (stepId: string) => {
    try {
      const updated = await apiRequest<RoadmapItem>(`/api/roadmaps/steps/${stepId}/toggle`, { method: "PATCH" });
      setRoadmaps((prev) => prev.map((r) => (r.id === updated.id ? updated : r)));
    } catch (err) {
      showToast("Generate Personal Roadmap", err instanceof Error ? err.message : "Generate a personal roadmap first", "info");
    }
  };

  const addDailyTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTaskTitle.trim()) return;
    await apiRequest("/api/student-services/planner/tasks", {
      method: "POST",
      body: JSON.stringify({ title: newTaskTitle.trim(), scheduled_date: newTaskDate, deadline: newTaskDate, priority: newTaskPriority }),
    });
    setNewTaskTitle("");
    await loadPlannerAndDifficulty();
  };

  const toggleTask = async (id: string) => {
    await apiRequest(`/api/student-services/planner/tasks/${id}/toggle`, { method: "PATCH" });
    await loadPlannerAndDifficulty();
  };

  const rescheduleMissed = async () => {
    const res = await apiRequest<{ message: string }>("/api/student-services/planner/reschedule-missed", { method: "POST" });
    showToast("Schedule Adjusted", res.message, "success");
    await loadPlannerAndDifficulty();
  };

  const autoGenerateTasks = async () => {
    await apiRequest("/api/student-services/planner/auto-generate", { method: "POST" });
    showToast("Priorities Added", "Recommended daily learning tasks added.", "success");
    await loadPlannerAndDifficulty();
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <BookOpen className="w-6 h-6 text-brand-600" /> Learning Navigator, Roadmaps & Smart Planner
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Courses, 3/6/12-month adaptive roadmaps, smart daily planner, and learning difficulty detection.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button size="sm" variant={tab === "courses" ? "primary" : "outline"} onClick={() => setTab("courses")}>Courses</Button>
            <Button size="sm" variant={tab === "roadmap" ? "primary" : "outline"} onClick={() => setTab("roadmap")}><Map className="w-4 h-4" /> 3/6/12m Roadmaps</Button>
            <Button size="sm" variant={tab === "daily_planner" ? "primary" : "outline"} onClick={() => setTab("daily_planner")}><CalendarCheck2 className="w-4 h-4" /> Daily Planner</Button>
            <Button size="sm" variant={tab === "difficulty" ? "primary" : "outline"} onClick={() => setTab("difficulty")}><AlertCircle className="w-4 h-4" /> Difficulty Detector</Button>
          </div>
        </div>

        {tab === "courses" && (
          <div className="space-y-5">
            <Card className="flex flex-wrap gap-3 items-center">
              <div className="relative flex-1 min-w-[200px]">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                <input value={search} onChange={(e) => setSearch(e.target.value)} onKeyDown={(e) => e.key === "Enter" && loadCourses()} placeholder="Search courses..." className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
              </div>
              <select value={provider} onChange={(e) => setProvider(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                <option value="">All Providers</option>
                {PROVIDERS.filter(Boolean).map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
              <select value={level} onChange={(e) => setLevel(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                <option value="">All Levels</option>
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
              <select value={freeFilter} onChange={(e) => setFreeFilter(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                <option value="">Free & Paid</option>
                <option value="free">Free</option>
                <option value="paid">Paid</option>
              </select>
              <Button size="sm" onClick={loadCourses}>Filter</Button>
            </Card>
            {loading ? <LoadingState message="Loading courses..." /> : courses.length === 0 ? <EmptyState title="No courses found" description="Try resetting filters." /> : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
                {courses.map((c) => (
                  <Card key={c.id} className="flex flex-col justify-between">
                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <Badge variant="blue">{c.provider}</Badge>
                        <Badge variant={c.is_free ? "green" : "amber"}>{c.is_free ? "Free" : "Paid"}</Badge>
                      </div>
                      <h3 className="font-bold text-base">{c.title}</h3>
                      <p className="text-xs text-slate-500 mt-0.5">{c.instructor_or_org} · {c.duration_hours} hrs</p>
                      <p className="text-xs text-slate-600 dark:text-slate-400 mt-2">{c.description}</p>
                    </div>
                    <div className="mt-4 pt-3 border-t border-slate-100 dark:border-slate-800 flex gap-2">
                      <a href={c.url} target="_blank" rel="noreferrer" className="flex-1"><Button size="sm" variant="outline" className="w-full">Open <ExternalLink className="w-3.5 h-3.5" /></Button></a>
                      <Button size="sm" variant="secondary" onClick={() => updateProgress(c.id, "in_progress", 50)}>Start</Button>
                      <Button size="sm" onClick={() => updateProgress(c.id, "completed", 100)}>Done</Button>
                    </div>
                  </Card>
                ))}
              </div>
            )}
          </div>
        )}

        {tab === "roadmap" && (
          <div className="space-y-5">
            <Card className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-3">
                <select value={selectedCareer} onChange={(e) => setSelectedCareer(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                  {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
                </select>
                <div className="flex gap-1.5">
                  {([3, 6, 12] as const).map((m) => (
                    <Button key={m} size="sm" variant={horizonMonths === m ? "primary" : "outline"} onClick={() => setHorizonMonths(m)}>
                      {m} Months
                    </Button>
                  ))}
                </div>
              </div>
              <Button onClick={generateHorizonRoadmap}>
                <Sparkles className="w-4 h-4" /> Generate {horizonMonths}-Month Roadmap
              </Button>
            </Card>

            {generatedHorizon && (
              <Card className="space-y-3 text-xs bg-brand-50/40 dark:bg-brand-950/20">
                <h3 className="font-bold text-sm">{generatedHorizon.title}</h3>
                <p><strong>Internship Prep:</strong> {generatedHorizon.internship_prep}</p>
                <p><strong>Interview Prep:</strong> {generatedHorizon.interview_prep}</p>
                <p><strong>Target Certifications:</strong> {generatedHorizon.certifications.join(", ")}</p>
                <div>
                  <p className="font-semibold mb-1">First 4 Weekly Tasks Preview:</p>
                  <ul className="list-disc pl-5 space-y-0.5">
                    {generatedHorizon.weekly_tasks.slice(0, 4).map((wt) => <li key={wt.week}>{wt.task} (Due {wt.due_date})</li>)}
                  </ul>
                </div>
              </Card>
            )}

            {roadmaps.map((rm) => (
              <Card key={rm.id} className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <Badge variant={rm.is_template ? "slate" : "green"}>{rm.is_template ? "Template" : "Personal Tracked"}</Badge>
                    <h2 className="text-lg font-bold mt-1">{rm.title}</h2>
                    <p className="text-xs text-slate-500">{rm.description}</p>
                  </div>
                  <span className="text-xl font-bold text-brand-600">{rm.completion_pct}%</span>
                </div>
                <div className="space-y-2.5">
                  {rm.steps.map((step) => (
                    <div key={step.id} className="p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 flex items-start gap-3">
                      <button onClick={() => toggleStep(step.id)} className="mt-0.5">
                        {step.is_completed ? <CheckCircle2 className="w-5 h-5 text-emerald-500" /> : <Circle className="w-5 h-5 text-slate-400" />}
                      </button>
                      <div className="text-xs">
                        <p className="font-semibold text-sm">{step.title}</p>
                        <p className="text-slate-500">{step.description}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            ))}
          </div>
        )}

        {tab === "daily_planner" && (
          <div className="grid lg:grid-cols-3 gap-6">
            <Card className="space-y-4">
              <h2 className="font-semibold">Add Daily Task</h2>
              <form onSubmit={addDailyTask} className="space-y-3 text-sm">
                <input required value={newTaskTitle} onChange={(e) => setNewTaskTitle(e.target.value)} placeholder="Task title..." className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                <div className="grid grid-cols-2 gap-2">
                  <input type="date" value={newTaskDate} onChange={(e) => setNewTaskDate(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <select value={newTaskPriority} onChange={(e) => setNewTaskPriority(e.target.value as "low" | "medium" | "high")} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                    <option value="high">High Priority</option>
                    <option value="medium">Medium</option>
                    <option value="low">Low</option>
                  </select>
                </div>
                <Button type="submit" className="w-full">Add Task</Button>
              </form>
              <div className="pt-3 border-t border-slate-200 dark:border-slate-800 space-y-2">
                <Button type="button" variant="outline" size="sm" onClick={autoGenerateTasks} className="w-full">
                  <Sparkles className="w-4 h-4" /> Auto-Recommend Priorities
                </Button>
                <Button type="button" variant="secondary" size="sm" onClick={rescheduleMissed} className="w-full">
                  <RefreshCw className="w-4 h-4" /> Reschedule Missed ({overdueCount})
                </Button>
              </div>
            </Card>
            <div className="lg:col-span-2 space-y-3">
              {tasks.map((t) => (
                <Card key={t.id} className="flex items-center justify-between gap-3 p-4">
                  <div className="flex items-center gap-3">
                    <button onClick={() => toggleTask(t.id)}>
                      {t.is_completed ? <CheckCircle2 className="w-5 h-5 text-emerald-500" /> : <Circle className="w-5 h-5 text-slate-400" />}
                    </button>
                    <div>
                      <p className={`text-sm font-semibold ${t.is_completed ? "line-through text-slate-400" : ""}`}>{t.title}</p>
                      <p className="text-xs text-slate-500">
                        <Calendar className="w-3 h-3 inline mr-1" /> {t.scheduled_date} · {t.category} · {t.estimated_minutes}m
                        {t.rescheduled_count > 0 && ` · Rescheduled ${t.rescheduled_count}x`}
                      </p>
                    </div>
                  </div>
                  <Badge variant={t.priority === "high" ? "rose" : "slate"}>{t.priority}</Badge>
                </Card>
              ))}
            </div>
          </div>
        )}

        {tab === "difficulty" && difficultyData && (
          <div className="space-y-5">
            <Card>
              <h2 className="font-semibold text-base">Learning Difficulty Analysis</h2>
              <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">{difficultyData.status_message}</p>
            </Card>
            <div className="grid md:grid-cols-2 gap-4">
              {difficultyData.difficult_topics.map((dt) => (
                <Card key={dt.topic} className="space-y-2 text-xs">
                  <div className="flex justify-between items-center">
                    <span className="font-bold text-sm">{dt.topic}</span>
                    <Badge variant={dt.severity === "High" ? "rose" : "amber"}>{dt.severity} ({dt.repeated_gap_count} gaps)</Badge>
                  </div>
                  <p><strong>Simpler Explanation:</strong> {dt.simpler_explanation}</p>
                  <p className="text-brand-600 dark:text-accent-400"><strong>Practice Next:</strong> {dt.suggested_practice}</p>
                </Card>
              ))}
            </div>
            {difficultyData.revision_schedule.length > 0 && (
              <Card>
                <h3 className="font-semibold mb-3">Personalized Revision Schedule</h3>
                <div className="space-y-2 text-xs">
                  {difficultyData.revision_schedule.map((rs) => (
                    <div key={rs.day + rs.topic} className="p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 flex justify-between">
                      <span><strong>{rs.day}</strong> — {rs.activity}</span>
                      <Badge variant="cyan">{rs.duration_minutes} mins</Badge>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
};
