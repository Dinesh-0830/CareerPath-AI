import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bell,
  Bookmark,
  CalendarClock,
  CheckCircle2,
  Download,
  Sparkles,
  Target,
  TrendingUp,
} from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiRequest, buildApiUrl, getStoredToken } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface DashboardData {
  student: {
    full_name: string;
    branch_code: string;
    branch_name: string;
    current_year: number;
    profile_completion: number;
    learning_streak_days: number;
    weekly_learning_hours: number;
  };
  readiness_score: number;
  counts: {
    skills_tracked: number;
    courses_completed: number;
    projects_completed: number;
    saved_or_applied_jobs: number;
    interview_attempts: number;
    average_interview_score: number;
    latest_resume_score?: number | null;
  };
  cluster?: { archetype: string } | null;
  recommended_careers: Array<{
    career_id: string;
    title: string;
    slug: string;
    match_score: number;
    salary_min_lpa: number;
    salary_max_lpa: number;
  }>;
  roadmap: {
    title?: string | null;
    steps: Array<{ title: string; level: string; is_completed: boolean }>;
  };
  weekly_goals: string[];
  upcoming_deadlines: Array<{ id: string; title: string; company_name: string; deadline: string; listing_type: string }>;
  bookmarks: Array<{ id: string; entity_type: string; title: string; subtitle?: string }>;
  next_steps: string[];
}

interface NotificationItem {
  id: string;
  title: string;
  message: string;
  is_read: boolean;
}

export const DashboardPage: React.FC = () => {
  const { showToast } = useToast();
  const [dash, setDash] = useState<DashboardData | null>(null);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  const loadDashboard = async () => {
    setLoading(true);
    try {
      const [d, n] = await Promise.all([
        apiRequest<DashboardData>("/api/progress/dashboard"),
        apiRequest<NotificationItem[]>("/api/notifications").catch(() => []),
      ]);
      setDash(d);
      setNotifications(n);
    } catch (err) {
      showToast("Dashboard error", err instanceof Error ? err.message : "Failed to load", "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadDashboard();
  }, []);

  const downloadRoadmapPdf = async () => {
    const token = getStoredToken();
    const res = await fetch(buildApiUrl("/api/progress/roadmap-pdf"), {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) {
      showToast("Download failed", "Could not generate roadmap PDF.", "error");
      return;
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "careerpath_personalized_roadmap.pdf";
    a.click();
    URL.revokeObjectURL(url);
  };

  const markRead = async (id: string) => {
    await apiRequest(`/api/notifications/${id}/read`, { method: "PATCH" });
    setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
  };

  return (
    <AppShell>
      {loading || !dash ? (
        <LoadingState message="Loading your personalized CareerPath AI dashboard..." />
      ) : (
        <div className="space-y-6">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="blue">{dash.student.branch_code} · Year {dash.student.current_year}</Badge>
                {dash.cluster && <Badge variant="cyan">{dash.cluster.archetype}</Badge>}
              </div>
              <h1 className="text-2xl font-bold mt-2">Welcome back, {dash.student.full_name}</h1>
              <p className="text-sm text-slate-600 dark:text-slate-400">{dash.student.branch_name}</p>
            </div>
            <Button onClick={downloadRoadmapPdf}>
              <Download className="w-4 h-4" /> Download Career Roadmap PDF
            </Button>
          </div>

          {/* KPI Strip */}
          <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
            <Card>
              <span className="text-xs text-slate-500">Career Readiness</span>
              <p className="text-2xl font-extrabold text-brand-600 mt-1">{dash.readiness_score}%</p>
            </Card>
            <Card>
              <span className="text-xs text-slate-500">Profile Completion</span>
              <p className="text-2xl font-extrabold text-cyan-600 mt-1">{dash.student.profile_completion}%</p>
            </Card>
            <Card>
              <span className="text-xs text-slate-500">Skills / Courses</span>
              <p className="text-2xl font-bold mt-1">
                {dash.counts.skills_tracked} <span className="text-xs text-slate-400">/ {dash.counts.courses_completed} done</span>
              </p>
            </Card>
            <Card>
              <span className="text-xs text-slate-500">Projects / Resume</span>
              <p className="text-2xl font-bold mt-1">
                {dash.counts.projects_completed}{" "}
                <span className="text-xs text-slate-400">
                  / {dash.counts.latest_resume_score != null ? `${dash.counts.latest_resume_score} ATS` : "No CV"}
                </span>
              </p>
            </Card>
            <Card>
              <span className="text-xs text-slate-500">Interview Avg</span>
              <p className="text-2xl font-bold text-emerald-600 mt-1">{dash.counts.average_interview_score}%</p>
            </Card>
          </div>

          {/* Top Recommendations Chart + Personalized Next Steps */}
          <div className="grid lg:grid-cols-3 gap-6">
            <Card className="lg:col-span-2">
              <div className="flex items-center justify-between mb-3">
                <h2 className="font-semibold flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-brand-600" /> Top Career Match Scores (Guidance Index)
                </h2>
                <Link to="/recommendations" className="text-xs text-brand-600 hover:underline">
                  Full Breakdown
                </Link>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={dash.recommended_careers} layout="vertical" margin={{ left: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                    <XAxis type="number" domain={[0, 100]} />
                    <YAxis type="category" dataKey="title" width={145} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="match_score" name="Match %" fill="#2563EB" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="space-y-3">
              <h2 className="font-semibold flex items-center gap-2">
                <Target className="w-5 h-5 text-accent-600" /> Personalized Next Steps
              </h2>
              <ul className="space-y-2 text-xs">
                {dash.next_steps.map((step) => (
                  <li key={step} className="p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200 dark:border-slate-800 flex items-start gap-2">
                    <TrendingUp className="w-4 h-4 text-brand-600 shrink-0 mt-0.5" />
                    <span>{step}</span>
                  </li>
                ))}
              </ul>
            </Card>
          </div>

          {/* Roadmap, Deadlines, Notifications & Bookmarks */}
          <div className="grid lg:grid-cols-3 gap-6">
            <Card className="space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold">Learning Roadmap & Goals</h2>
                <Link to="/learning" className="text-xs text-brand-600 hover:underline">Open</Link>
              </div>
              {dash.roadmap.steps.length > 0 ? (
                <div className="space-y-2">
                  {dash.roadmap.steps.map((s) => (
                    <div key={s.title} className="flex items-center gap-2 text-xs">
                      <CheckCircle2 className={`w-4 h-4 ${s.is_completed ? "text-emerald-500" : "text-slate-300"}`} />
                      <span className={s.is_completed ? "line-through text-slate-400" : ""}>{s.title}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500">
                  Visit Learning Navigator to personalize a roadmap for your target role.
                </p>
              )}
              {dash.weekly_goals.length > 0 && (
                <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
                  <p className="text-xs font-semibold mb-1">Weekly Study Goals ({dash.student.weekly_learning_hours}h/wk)</p>
                  <ul className="list-disc pl-4 text-xs text-slate-500 space-y-0.5">
                    {dash.weekly_goals.slice(0, 3).map((g) => <li key={g}>{g}</li>)}
                  </ul>
                </div>
              )}
            </Card>

            <Card className="space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold flex items-center gap-2">
                  <CalendarClock className="w-4 h-4 text-brand-600" /> Upcoming Deadlines (Demo)
                </h2>
                <Link to="/jobs" className="text-xs text-brand-600 hover:underline">All Jobs</Link>
              </div>
              <div className="space-y-2">
                {dash.upcoming_deadlines.map((d) => (
                  <div key={d.id} className="p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold">{d.title}</span>
                      <Badge variant="amber">{d.deadline}</Badge>
                    </div>
                    <p className="text-slate-500">{d.company_name}</p>
                  </div>
                ))}
              </div>
            </Card>

            <Card className="space-y-4">
              <div>
                <h2 className="font-semibold flex items-center gap-2 mb-2">
                  <Bell className="w-4 h-4 text-brand-600" /> Notifications
                </h2>
                <div className="space-y-2 max-h-40 overflow-y-auto">
                  {notifications.map((n) => (
                    <div
                      key={n.id}
                      onClick={() => !n.is_read && markRead(n.id)}
                      className={`p-2.5 rounded-xl border text-xs cursor-pointer ${
                        n.is_read
                          ? "border-slate-100 dark:border-slate-800 opacity-70"
                          : "border-brand-200 dark:border-brand-800 bg-brand-50/50 dark:bg-brand-950/30"
                      }`}
                    >
                      <p className="font-semibold">{n.title}</p>
                      <p className="text-slate-600 dark:text-slate-400">{n.message}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
                <h3 className="font-semibold text-sm flex items-center gap-1.5 mb-2">
                  <Bookmark className="w-4 h-4 text-accent-600" /> Saved Bookmarks ({dash.bookmarks.length})
                </h3>
                {dash.bookmarks.length === 0 ? (
                  <p className="text-xs text-slate-500">Bookmark careers in Career Explorer to track them here.</p>
                ) : (
                  <div className="flex flex-wrap gap-1.5">
                    {dash.bookmarks.map((b) => <Badge key={b.id} variant="cyan">{b.title}</Badge>)}
                  </div>
                )}
              </div>
            </Card>
          </div>
        </div>
      )}
    </AppShell>
  );
};
