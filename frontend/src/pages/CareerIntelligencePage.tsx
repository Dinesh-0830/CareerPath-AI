import React, { useEffect, useState } from "react";
import {
  Activity,
  Award,
  BarChart3,
  Brain,
  GitCompare,
  IndianRupee,
  Info,
  Scale,
  TrendingUp,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiRequest } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface CareerTwinData {
  profile_summary: string;
  readiness_score: number;
  strengths: string[];
  missing_skills: string[];
  improvement_areas: string[];
  pathway_simulations: Array<{
    career_slug: string;
    career_title: string;
    match_score: number;
    missing_skills_count: number;
    estimated_prep_weeks: number;
    salary_band_lpa: string;
    explanation: string;
  }>;
  snapshot_metrics: { branch_code?: string; cgpa?: number; academic_year?: number; archetype?: string };
}

interface ReadinessData {
  overall_readiness_score: number;
  categories: Array<{ category: string; score: number; weight_pct: number }>;
  missing_requirements: string[];
  improvement_suggestions: string[];
  preparation_roadmap: Array<{ phase: string; focus: string; target: string }>;
  disclaimer: string;
}

interface SkillPredItem {
  skill: string;
  importance_score: number;
  priority: string;
  trend_tag: string;
  reason: string;
  source_name: string;
  last_verified_date?: string;
}

interface DemandItem {
  id: string;
  career_role: string;
  branch_code: string;
  demand_index: number;
  yoy_growth_pct: number;
  top_locations: string[];
  emerging_skills: string[];
  frequent_jd_skills: string[];
  industry_notes: string;
  source_name: string;
  last_verified_date?: string;
}

export const CareerIntelligencePage: React.FC = () => {
  const { showToast } = useToast();
  const [tab, setTab] = useState<"twin" | "skills_demand" | "salary_compare">("twin");
  const [loading, setLoading] = useState(true);

  const [twin, setTwin] = useState<CareerTwinData | null>(null);
  const [readiness, setReadiness] = useState<ReadinessData | null>(null);
  const [predictions, setPredictions] = useState<SkillPredItem[]>([]);
  const [demandList, setDemandList] = useState<DemandItem[]>([]);
  const [careers, setCareers] = useState<Array<{ slug: string; title: string }>>([]);

  // Salary predictor state
  const [salSlug, setSalSlug] = useState("full-stack-developer");
  const [salExp, setSalExp] = useState(1);
  const [salLoc, setSalLoc] = useState("Hyderabad");
  const [salSkills, setSalSkills] = useState("Python, React.js, SQL, Docker");
  const [salaryResult, setSalaryResult] = useState<{
    career_role: string;
    currency: string;
    estimated_min_lpa: number;
    estimated_median_lpa: number;
    estimated_max_lpa: number;
    entry_vs_experienced: Array<{ band: string; min_lpa: number; max_lpa: number }>;
    factors: string[];
    source_name: string;
    last_updated_date?: string;
    disclaimer: string;
  } | null>(null);

  // Career comparison & Decision simulator
  const [optA, setOptA] = useState("data-analyst");
  const [optB, setOptB] = useState("data-scientist");
  const [simResult, setSimResult] = useState<{
    option_a: { title: string; skills_needed: string[]; missing_for_you: string[]; estimated_prep_months: number; salary_range: string; demand_index: number; relevant_projects: string[]; advantages: string[]; limitations: string[] };
    option_b: { title: string; skills_needed: string[]; missing_for_you: string[]; estimated_prep_months: number; salary_range: string; demand_index: number; relevant_projects: string[]; advantages: string[]; limitations: string[] };
    disclaimer: string;
  } | null>(null);

  const [compItems, setCompItems] = useState<Array<{
    slug: string; title: string; salary_range_lpa: string; demand_index: number; learning_duration_weeks: number; education: string; certifications: string[];
  }>>([]);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      apiRequest<CareerTwinData>("/api/intelligence/career-twin"),
      apiRequest<ReadinessData>("/api/intelligence/placement-readiness"),
      apiRequest<{ predictions: SkillPredItem[] }>("/api/intelligence/skill-predictions"),
      apiRequest<DemandItem[]>("/api/intelligence/career-demand"),
      apiRequest<{ items: Array<{ slug: string; title: string }> }>("/api/careers?page_size=50"),
      apiRequest<{ careers: typeof compItems }>("/api/intelligence/compare-careers?slugs=full-stack-developer,ai-engineer,data-scientist,cybersecurity-analyst"),
    ])
      .then(([tw, rd, pr, dm, cr, cp]) => {
        setTwin(tw);
        setReadiness(rd);
        setPredictions(pr.predictions);
        setDemandList(dm);
        setCareers(cr.items);
        setCompItems(cp.careers);
      })
      .catch((err) => showToast("Load Error", err instanceof Error ? err.message : "Failed", "error"))
      .finally(() => setLoading(false));
  }, []);

  const runSalaryPredictor = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiRequest<typeof salaryResult>("/api/intelligence/salary-predictor", {
        method: "POST",
        body: JSON.stringify({
          career_slug: salSlug,
          experience_years: salExp,
          location: salLoc,
          skills: salSkills.split(",").map((s) => s.trim()).filter(Boolean),
        }),
      });
      setSalaryResult(res);
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const runDecisionSimulator = async () => {
    try {
      const res = await apiRequest<typeof simResult>("/api/intelligence/decision-simulator", {
        method: "POST",
        body: JSON.stringify({ option_a_slug: optA, option_b_slug: optB }),
      });
      setSimResult(res);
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
              <Brain className="w-6 h-6 text-brand-600" /> AI Career Twin, Readiness & Market Intelligence
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Digital career twin, placement readiness breakdown, smart skill trends, salary predictor, and decision simulator.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button size="sm" variant={tab === "twin" ? "primary" : "outline"} onClick={() => setTab("twin")}>
              <Activity className="w-4 h-4" /> Career Twin & Readiness
            </Button>
            <Button size="sm" variant={tab === "skills_demand" ? "primary" : "outline"} onClick={() => setTab("skills_demand")}>
              <TrendingUp className="w-4 h-4" /> Skill Trends & Demand
            </Button>
            <Button size="sm" variant={tab === "salary_compare" ? "primary" : "outline"} onClick={() => setTab("salary_compare")}>
              <Scale className="w-4 h-4" /> Salary & Decision Sim
            </Button>
          </div>
        </div>

        {loading ? (
          <LoadingState message="Synthesizing Career Twin & intelligence metrics..." />
        ) : tab === "twin" && twin && readiness ? (
          <div className="space-y-6">
            <Card className="space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <div className="flex flex-wrap gap-2">
                    <Badge variant="blue">{twin.snapshot_metrics.branch_code || "B.Tech"}</Badge>
                    {twin.snapshot_metrics.archetype && <Badge variant="cyan">{twin.snapshot_metrics.archetype}</Badge>}
                  </div>
                  <h2 className="text-xl font-bold mt-2">Digital Career Twin</h2>
                  <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">{twin.profile_summary}</p>
                </div>
                <div className="text-right shrink-0">
                  <span className="text-xs text-slate-500 block">Placement Readiness Indicator</span>
                  <span className="text-3xl font-extrabold text-brand-600 dark:text-accent-400">
                    {readiness.overall_readiness_score}%
                  </span>
                </div>
              </div>

              <div className="grid md:grid-cols-2 gap-4 text-xs">
                <div className="p-3.5 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900">
                  <h3 className="font-semibold text-emerald-800 dark:text-emerald-300 mb-1.5">Current Strengths & Interests</h3>
                  <div className="flex flex-wrap gap-1.5">
                    {twin.strengths.map((s) => <Badge key={s} variant="green">{s}</Badge>)}
                  </div>
                </div>
                <div className="p-3.5 rounded-xl bg-amber-50/70 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900">
                  <h3 className="font-semibold text-amber-800 dark:text-amber-300 mb-1.5">Priority Missing Skills</h3>
                  <div className="flex flex-wrap gap-1.5">
                    {twin.missing_skills.length > 0 ? (
                      twin.missing_skills.map((m) => <Badge key={m} variant="amber">{m}</Badge>)
                    ) : (
                      <span>Core target skills covered!</span>
                    )}
                  </div>
                </div>
              </div>
            </Card>

            {/* Placement Readiness Score Breakdown */}
            <div className="grid lg:grid-cols-2 gap-6">
              <Card>
                <h2 className="font-semibold mb-3 flex items-center gap-2">
                  <Award className="w-5 h-5 text-brand-600" /> Placement Readiness Breakdown
                </h2>
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={readiness.categories} layout="vertical" margin={{ left: 30 }}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                      <XAxis type="number" domain={[0, 100]} />
                      <YAxis type="category" dataKey="category" width={135} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="score" name="Category Score" fill="#2563EB" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-[11px] text-slate-400 mt-2">{readiness.disclaimer}</p>
              </Card>

              <Card className="space-y-4">
                <h2 className="font-semibold">Simulated Career Pathways</h2>
                <div className="space-y-3">
                  {twin.pathway_simulations.map((p) => (
                    <div key={p.career_slug} className="p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-navy-950/60 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-sm">{p.career_title}</span>
                        <Badge variant="blue">{p.match_score}% Match</Badge>
                      </div>
                      <p className="text-slate-500 mt-1">
                        {p.salary_band_lpa} · ~{p.estimated_prep_weeks} weeks prep · {p.missing_skills_count} missing skills
                      </p>
                    </div>
                  ))}
                </div>
                <div>
                  <h3 className="text-xs font-semibold uppercase text-slate-500 mb-1.5">Preparation Suggestions</h3>
                  <ul className="list-disc pl-5 text-xs space-y-1 text-slate-600 dark:text-slate-300">
                    {readiness.improvement_suggestions.map((s) => <li key={s}>{s}</li>)}
                  </ul>
                </div>
              </Card>
            </div>
          </div>
        ) : tab === "skills_demand" ? (
          <div className="space-y-6">
            <Card>
              <h2 className="font-semibold mb-3 flex items-center gap-2">
                <BarChart3 className="w-5 h-5 text-brand-600" /> Career Demand Index & YoY Growth Across Roles
              </h2>
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={demandList}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                    <XAxis dataKey="career_role" tick={{ fontSize: 10 }} interval={0} angle={-15} textAnchor="end" height={60} />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="demand_index" name="Demand Index (1-100)" fill="#2563EB" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="yoy_growth_pct" name="YoY Growth %" fill="#06B6D4" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <div className="grid lg:grid-cols-2 gap-6">
              <Card className="space-y-3">
                <h2 className="font-semibold">Smart Skill Predictions (Learn Next)</h2>
                <div className="space-y-2.5 max-h-96 overflow-y-auto pr-1">
                  {predictions.map((pr) => (
                    <div key={pr.skill} className="p-3 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-navy-950/60 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-sm">{pr.skill}</span>
                        <div className="flex gap-1.5">
                          <Badge variant={pr.priority === "High" ? "rose" : "amber"}>{pr.priority} Priority</Badge>
                          <Badge variant="cyan">Importance {pr.importance_score}</Badge>
                        </div>
                      </div>
                      <p className="text-brand-600 dark:text-accent-400 font-medium mt-1">{pr.trend_tag}</p>
                      <p className="text-slate-600 dark:text-slate-400 mt-1">{pr.reason}</p>
                      <p className="text-[11px] text-slate-400 mt-1">
                        Source: {pr.source_name} · Verified: {pr.last_verified_date}
                      </p>
                    </div>
                  ))}
                </div>
              </Card>

              <Card className="space-y-3">
                <h2 className="font-semibold">Hiring Hubs & Frequent JD Skills</h2>
                <div className="space-y-2.5 max-h-96 overflow-y-auto pr-1">
                  {demandList.map((d) => (
                    <div key={d.id} className="p-3 rounded-xl border border-slate-200 dark:border-slate-800 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-sm">{d.career_role}</span>
                        <Badge variant="blue">{d.branch_code}</Badge>
                      </div>
                      <p className="text-slate-500 mt-1">Top Hubs: {d.top_locations.join(", ")}</p>
                      <p className="mt-1"><strong>Emerging:</strong> {d.emerging_skills.join(", ")}</p>
                      <p className="mt-0.5 text-slate-500"><strong>Frequent JD Skills:</strong> {d.frequent_jd_skills.join(", ")}</p>
                    </div>
                  ))}
                </div>
              </Card>
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {/* Salary Predictor */}
            <div className="grid lg:grid-cols-2 gap-6">
              <Card>
                <h2 className="font-semibold flex items-center gap-2 mb-4">
                  <IndianRupee className="w-5 h-5 text-brand-600" /> Career Salary Predictor
                </h2>
                <form onSubmit={runSalaryPredictor} className="space-y-3 text-sm">
                  <div>
                    <label className="block text-xs font-medium mb-1">Career Role</label>
                    <select value={salSlug} onChange={(e) => setSalSlug(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                      {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
                    </select>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-medium mb-1">Experience (Years)</label>
                      <input type="number" step="0.5" min={0} max={25} value={salExp} onChange={(e) => setSalExp(Number(e.target.value))} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                    </div>
                    <div>
                      <label className="block text-xs font-medium mb-1">Location</label>
                      <input value={salLoc} onChange={(e) => setSalLoc(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                    </div>
                  </div>
                  <div>
                    <label className="block text-xs font-medium mb-1">Skills (comma-separated)</label>
                    <input value={salSkills} onChange={(e) => setSalSkills(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  </div>
                  <Button type="submit" className="w-full">Estimate Salary Range</Button>
                </form>
              </Card>

              <Card>
                {salaryResult ? (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <h3 className="font-bold text-lg">{salaryResult.career_role}</h3>
                      <Badge variant="amber">Estimated Range</Badge>
                    </div>
                    <div className="grid grid-cols-3 gap-3 text-center">
                      <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60">
                        <span className="text-[11px] text-slate-500 block">Min</span>
                        <span className="text-lg font-bold">₹{salaryResult.estimated_min_lpa}L</span>
                      </div>
                      <div className="p-3 rounded-xl bg-brand-50 dark:bg-brand-950/40">
                        <span className="text-[11px] text-slate-500 block">Median Est.</span>
                        <span className="text-xl font-extrabold text-brand-600">₹{salaryResult.estimated_median_lpa}L</span>
                      </div>
                      <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60">
                        <span className="text-[11px] text-slate-500 block">Max</span>
                        <span className="text-lg font-bold">₹{salaryResult.estimated_max_lpa}L</span>
                      </div>
                    </div>
                    <ul className="list-disc pl-5 text-xs space-y-1 text-slate-600 dark:text-slate-300">
                      {salaryResult.factors.map((f) => <li key={f}>{f}</li>)}
                    </ul>
                    <p className="text-[11px] text-slate-400">
                      Source: {salaryResult.source_name} ({salaryResult.last_updated_date}) · {salaryResult.disclaimer}
                    </p>
                  </div>
                ) : (
                  <div className="h-full flex items-center justify-center text-xs text-slate-500">
                    Run the Salary Predictor to view entry vs experienced market estimates and factor explanations.
                  </div>
                )}
              </Card>
            </div>

            {/* Career Decision Simulator */}
            <Card className="space-y-4">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <h2 className="font-semibold flex items-center gap-2">
                    <GitCompare className="w-5 h-5 text-brand-600" /> Career Decision Simulator
                  </h2>
                  <p className="text-xs text-slate-500">Compare two career choices side-by-side (skills, prep time, projects, advantages & limitations).</p>
                </div>
                <div className="flex flex-wrap gap-2 items-center">
                  <select value={optA} onChange={(e) => setOptA(e.target.value)} className="px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs">
                    {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
                  </select>
                  <span className="text-xs font-bold text-slate-400">VS</span>
                  <select value={optB} onChange={(e) => setOptB(e.target.value)} className="px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs">
                    {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
                  </select>
                  <Button size="sm" onClick={runDecisionSimulator}>Compare Paths</Button>
                </div>
              </div>

              {simResult && (
                <>
                  <div className="grid md:grid-cols-2 gap-4">
                    {[simResult.option_a, simResult.option_b].map((opt) => (
                      <div key={opt.title} className="p-4 rounded-2xl border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-navy-950/60 space-y-2 text-xs">
                        <div className="flex items-center justify-between">
                          <h3 className="font-bold text-base">{opt.title}</h3>
                          <Badge variant="cyan">Demand {opt.demand_index}/100</Badge>
                        </div>
                        <p><strong>Prep Time:</strong> ~{opt.estimated_prep_months} months · <strong>Est. Band:</strong> {opt.salary_range}</p>
                        <p><strong>Required Skills:</strong> {opt.skills_needed.join(", ")}</p>
                        <p><strong>Missing for You:</strong> {opt.missing_for_you.join(", ") || "None"}</p>
                        <p><strong>Relevant Projects:</strong> {opt.relevant_projects.join(", ") || "Capstone project"}</p>
                        <p className="text-emerald-700 dark:text-emerald-400"><strong>Advantages:</strong> {opt.advantages.join(" | ")}</p>
                        <p className="text-amber-700 dark:text-amber-400"><strong>Limitations:</strong> {opt.limitations.join(" | ")}</p>
                      </div>
                    ))}
                  </div>
                  <p className="text-[11px] text-slate-400 flex items-center gap-1">
                    <Info className="w-3.5 h-3.5" /> {simResult.disclaimer}
                  </p>
                </>
              )}
            </Card>

            {/* Multi-Career Comparison Matrix */}
            <Card className="overflow-x-auto">
              <h2 className="font-semibold mb-3">Multi-Career Comparison Matrix</h2>
              <table className="w-full text-xs text-left">
                <thead className="uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                  <tr>
                    <th className="py-2 pr-4">Role</th>
                    <th className="py-2 pr-4">Salary Range</th>
                    <th className="py-2 pr-4">Demand</th>
                    <th className="py-2 pr-4">Prep Weeks</th>
                    <th className="py-2 pr-4">Certifications</th>
                  </tr>
                </thead>
                <tbody>
                  {compItems.map((c) => (
                    <tr key={c.slug} className="border-b border-slate-100 dark:border-slate-800/60">
                      <td className="py-2.5 pr-4 font-bold">{c.title}</td>
                      <td className="py-2.5 pr-4">{c.salary_range_lpa}</td>
                      <td className="py-2.5 pr-4"><Badge variant="blue">{c.demand_index}/100</Badge></td>
                      <td className="py-2.5 pr-4">{c.learning_duration_weeks} wks</td>
                      <td className="py-2.5 pr-4">{c.certifications.slice(0, 2).join(", ")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Card>
          </div>
        )}
      </div>
    </AppShell>
  );
};
