import React, { useEffect, useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { CheckCircle2, Clock, Target } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiRequest } from "@/services/api";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, ErrorState, LoadingState } from "@/components/ui/Common";

interface CareerOption {
  slug: string;
  title: string;
}

interface GapSkill {
  skill_id: string;
  skill_name: string;
  category: string;
  required_level: string;
  target_score: number;
  current_level: string;
  current_score: number;
  gap_points: number;
  priority: string;
  is_completed: boolean;
  practical_exercise: string;
  recommended_courses: Array<{ id: string; title: string; provider: string; is_free: boolean; url: string }>;
  suggested_projects: Array<{ id: string; slug: string; title: string; difficulty: string }>;
}

interface GapResponse {
  career: { id: string; slug: string; title: string };
  readiness_pct: number;
  skill_gap_pct: number;
  completed_count: number;
  pending_count: number;
  comparisons: GapSkill[];
  completed_skills: GapSkill[];
  pending_skills: GapSkill[];
  radar_data: Array<{ skill: string; current: number; target: number }>;
}

export const SkillGapPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [careers, setCareers] = useState<CareerOption[]>([]);
  const [selectedSlug, setSelectedSlug] = useState(searchParams.get("career") || "full-stack-developer");
  const [gapData, setGapData] = useState<GapResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<{ items: CareerOption[] }>("/api/careers?page_size=50")
      .then((res) => setCareers(res.items))
      .catch(() => {});
  }, []);

  const loadGap = () => {
    setLoading(true);
    setError("");
    apiRequest<GapResponse>(`/api/skills/gap-analysis?career_slug=${encodeURIComponent(selectedSlug)}`)
      .then(setGapData)
      .catch((err) => setError(err instanceof Error ? err.message : "Could not compute skill gap."))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadGap();
  }, [selectedSlug]);

  const handleCareerChange = (slug: string) => {
    setSelectedSlug(slug);
    setSearchParams({ career: slug });
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <Target className="w-6 h-6 text-brand-600" /> Skill Gap Analyzer
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Compare your current skill levels against target engineering role benchmarks.
            </p>
          </div>
          <select
            value={selectedSlug}
            onChange={(e) => handleCareerChange(e.target.value)}
            className="px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 text-sm font-medium"
          >
            {careers.map((c) => (
              <option key={c.slug} value={c.slug}>{c.title}</option>
            ))}
          </select>
        </div>

        {loading ? (
          <LoadingState message="Computing skill gap radar..." />
        ) : error || !gapData ? (
          <ErrorState message={error || "Skill gap data unavailable."} onRetry={loadGap} />
        ) : (
          <>
            {/* Summary KPI Cards */}
            <div className="grid sm:grid-cols-4 gap-4">
              <Card>
                <span className="text-xs text-slate-500">Target Role</span>
                <p className="text-base font-bold mt-1">{gapData.career.title}</p>
              </Card>
              <Card>
                <span className="text-xs text-slate-500">Role Readiness</span>
                <p className="text-2xl font-extrabold text-emerald-600 mt-1">{gapData.readiness_pct}%</p>
              </Card>
              <Card>
                <span className="text-xs text-slate-500">Skill Gap</span>
                <p className="text-2xl font-extrabold text-amber-600 mt-1">{gapData.skill_gap_pct}%</p>
              </Card>
              <Card>
                <span className="text-xs text-slate-500">Completed / Pending</span>
                <p className="text-xl font-bold mt-1">
                  {gapData.completed_count} <span className="text-slate-400 text-sm">done</span> / {gapData.pending_count}{" "}
                  <span className="text-slate-400 text-sm">pending</span>
                </p>
              </Card>
            </div>

            {/* Charts Row */}
            <div className="grid lg:grid-cols-2 gap-6">
              <Card>
                <h2 className="font-semibold mb-3">Current vs Target Skill Radar</h2>
                <div className="h-80 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={gapData.radar_data}>
                      <PolarGrid />
                      <PolarAngleAxis dataKey="skill" tick={{ fontSize: 11 }} />
                      <PolarRadiusAxis domain={[0, 100]} />
                      <Radar name="Current" dataKey="current" stroke="#06B6D4" fill="#06B6D4" fillOpacity={0.35} />
                      <Radar name="Target" dataKey="target" stroke="#2563EB" fill="#2563EB" fillOpacity={0.2} />
                      <Legend />
                      <Tooltip />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </Card>

              <Card>
                <h2 className="font-semibold mb-3">Skill Score Comparison</h2>
                <div className="h-80 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={gapData.radar_data} layout="vertical" margin={{ left: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                      <XAxis type="number" domain={[0, 100]} />
                      <YAxis type="category" dataKey="skill" width={115} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="current" name="Your Level" fill="#06B6D4" radius={[0, 4, 4, 0]} />
                      <Bar dataKey="target" name="Role Target" fill="#2563EB" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Card>
            </div>

            {/* Priority Pending Skills + Completed Skills */}
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-4">
                <h2 className="font-semibold text-lg flex items-center gap-2">
                  <Clock className="w-5 h-5 text-amber-500" /> Priority Skill Gaps ({gapData.pending_skills.length})
                </h2>
                {gapData.pending_skills.map((item) => (
                  <Card key={item.skill_id} className="space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <span className="font-bold text-base">{item.skill_name}</span>
                        <span className="text-xs text-slate-500 ml-2">
                          Current: {item.current_level} ({item.current_score}) → Target: {item.required_level} ({item.target_score})
                        </span>
                      </div>
                      <Badge variant={item.priority === "High" ? "rose" : "amber"}>
                        {item.priority} Priority
                      </Badge>
                    </div>
                    <div className="w-full h-2.5 rounded-full bg-slate-200 dark:bg-navy-800 overflow-hidden">
                      <div
                        className="h-full bg-accent-500 rounded-full"
                        style={{ width: `${Math.min(100, Math.round((item.current_score / item.target_score) * 100))}%` }}
                      />
                    </div>
                    <p className="text-xs text-slate-600 dark:text-slate-300">
                      <strong>Practical Exercise:</strong> {item.practical_exercise}
                    </p>
                    <div className="flex flex-wrap gap-2 text-xs">
                      {item.recommended_courses.map((c) => (
                        <a
                          key={c.id}
                          href={c.url}
                          target="_blank"
                          rel="noreferrer"
                          className="px-2.5 py-1 rounded-lg bg-brand-50 dark:bg-brand-950/50 text-brand-700 dark:text-accent-400 border border-brand-200 dark:border-brand-800 hover:underline"
                        >
                          {c.title} ({c.provider})
                        </a>
                      ))}
                      {item.suggested_projects.map((p) => (
                        <Link
                          key={p.id}
                          to={`/projects?search=${encodeURIComponent(p.title)}`}
                          className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-navy-800 text-slate-700 dark:text-slate-200 hover:underline"
                        >
                          Project: {p.title}
                        </Link>
                      ))}
                    </div>
                  </Card>
                ))}
              </div>

              <div className="space-y-4">
                <h2 className="font-semibold text-lg flex items-center gap-2">
                  <CheckCircle2 className="w-5 h-5 text-emerald-500" /> Completed Skills ({gapData.completed_skills.length})
                </h2>
                <Card className="space-y-3">
                  {gapData.completed_skills.length === 0 ? (
                    <p className="text-xs text-slate-500">
                      Add your existing skills in Student Profile to see completed competencies here.
                    </p>
                  ) : (
                    gapData.completed_skills.map((item) => (
                      <div key={item.skill_id} className="p-3 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900">
                        <div className="flex items-center justify-between">
                          <span className="font-semibold text-sm">{item.skill_name}</span>
                          <Badge variant="green">{item.current_level}</Badge>
                        </div>
                        <p className="text-xs text-slate-500 mt-1">
                          Meets target ({item.required_level})
                        </p>
                      </div>
                    ))
                  )}
                  <Link to="/profile" className="block pt-2">
                    <Button size="sm" variant="outline" className="w-full">
                      Update My Skills
                    </Button>
                  </Link>
                </Card>
              </div>
            </div>
          </>
        )}
      </div>
    </AppShell>
  );
};
