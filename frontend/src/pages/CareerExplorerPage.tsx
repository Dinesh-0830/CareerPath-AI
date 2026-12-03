import React, { useEffect, useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import { ArrowRightLeft, Bookmark, Compass, Search, TrendingUp } from "lucide-react";
import { apiRequest } from "@/services/api";
import type { Branch } from "@/types";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, EmptyState, LoadingState, Modal } from "@/components/ui/Common";

interface CareerItem {
  id: string;
  title: string;
  slug: string;
  category: string;
  summary: string;
  responsibilities: string[];
  soft_skills: string[];
  programming_languages: string[];
  tools_technologies: string[];
  educational_qualifications: string;
  recommended_certifications: string[];
  experience_level: string;
  salary_min_lpa: number;
  salary_max_lpa: number;
  salary_location_context: string;
  growth_outlook: string;
  branches: Array<{ code: string; name: string; relevance_score: number; is_primary: boolean }>;
  required_skills: Array<{ skill_id: string; name: string; required_level: string; is_mandatory: boolean }>;
  provenance: { data_status: string; last_verified_date?: string; source_name: string };
}

export const CareerExplorerPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const { user } = useAuth();
  const { showToast } = useToast();

  const [careers, setCareers] = useState<CareerItem[]>([]);
  const [branches, setBranches] = useState<Branch[]>([]);
  const [selectedBranch, setSelectedBranch] = useState(searchParams.get("branch") || "");
  const [search, setSearch] = useState(searchParams.get("search") || "");
  const [loading, setLoading] = useState(true);
  const [activeCareer, setActiveCareer] = useState<CareerItem | null>(null);

  const [fromSlug, setFromSlug] = useState("software-developer");
  const [toSlug, setToSlug] = useState("machine-learning-engineer");
  const [simResult, setSimResult] = useState<{
    from_career: string;
    to_career: string;
    skill_overlap_pct: number;
    transferable_skills: string[];
    new_skills_needed: Array<{ name: string; required_level: string }>;
    estimated_transition_weeks: number;
    salary_delta_max_lpa: number;
  } | null>(null);

  const fetchCareers = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (selectedBranch) params.set("branch", selectedBranch);
      if (search.trim()) params.set("search", search.trim());
      const [cRes, bRes] = await Promise.all([
        apiRequest<{ items: CareerItem[] }>(`/api/careers?${params.toString()}`),
        apiRequest<Branch[]>("/api/branches"),
      ]);
      setCareers(cRes.items);
      setBranches(bRes);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchCareers();
  }, [selectedBranch]);

  const handleSimulate = async () => {
    try {
      const res = await apiRequest<typeof simResult>(
        `/api/careers/simulate-change?from_slug=${fromSlug}&to_slug=${toSlug}`
      );
      setSimResult(res);
    } catch (err) {
      showToast("Simulation failed", err instanceof Error ? err.message : "Error", "error");
    }
  };

  const handleBookmark = async (career: CareerItem) => {
    if (!user) {
      showToast("Sign in required", "Please sign in to bookmark careers.", "info");
      return;
    }
    try {
      await apiRequest("/api/community/bookmarks", {
        method: "POST",
        body: JSON.stringify({
          entity_type: "career",
          entity_id: career.id,
          title: career.title,
          subtitle: career.category,
        }),
      });
      showToast("Saved", `${career.title} bookmarked.`, "success");
    } catch (err) {
      showToast("Bookmark note", err instanceof Error ? err.message : "Saved", "info");
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <Compass className="w-6 h-6 text-brand-600" /> B.Tech Career Explorer
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Explore engineering roles, required skills, salary bands, and growth paths by branch.
            </p>
          </div>
          <div className="flex gap-2">
            <div className="relative">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && fetchCareers()}
                placeholder="Search role or skill..."
                className="pl-9 pr-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 text-sm"
              />
            </div>
            <Button size="sm" onClick={fetchCareers}>Search</Button>
          </div>
        </div>

        {/* Branch Filter Pills */}
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setSelectedBranch("")}
            className={`px-3 py-1.5 rounded-xl text-xs font-medium border ${
              selectedBranch === ""
                ? "bg-brand-600 text-white border-brand-600"
                : "bg-white dark:bg-navy-900 border-slate-200 dark:border-slate-800"
            }`}
          >
            All Branches
          </button>
          {branches.map((b) => (
            <button
              key={b.id}
              onClick={() => setSelectedBranch(b.code)}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium border ${
                selectedBranch === b.code
                  ? "bg-brand-600 text-white border-brand-600"
                  : "bg-white dark:bg-navy-900 border-slate-200 dark:border-slate-800"
              }`}
            >
              {b.code}
            </button>
          ))}
        </div>

        {loading ? (
          <LoadingState message="Loading career roles..." />
        ) : careers.length === 0 ? (
          <EmptyState
            title="No matching career roles"
            description="Try clearing filters or searching for another keyword."
            action={<Button onClick={() => { setSelectedBranch(""); setSearch(""); }}>Reset Filters</Button>}
          />
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
            {careers.map((career) => (
              <Card key={career.id} className="flex flex-col justify-between hover:shadow-md transition-shadow">
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <Badge variant="blue">{career.category}</Badge>
                    <Badge variant="amber">{career.provenance.data_status}</Badge>
                  </div>
                  <h3 className="text-lg font-bold mt-3 text-slate-900 dark:text-white">{career.title}</h3>
                  <p className="text-xs text-slate-600 dark:text-slate-400 mt-1.5 line-clamp-2">{career.summary}</p>
                  <div className="flex flex-wrap gap-1.5 mt-3">
                    {career.branches.slice(0, 4).map((b) => (
                      <span key={b.code} className="px-2 py-0.5 rounded-md bg-slate-100 dark:bg-navy-800 text-[11px] font-medium">
                        {b.code}
                      </span>
                    ))}
                  </div>
                  <div className="mt-4 pt-3 border-t border-slate-100 dark:border-slate-800 text-xs flex items-center justify-between">
                    <span className="font-semibold text-emerald-600 dark:text-emerald-400">
                      Est. ₹{career.salary_min_lpa}–{career.salary_max_lpa} LPA
                    </span>
                    <span className="text-slate-400">{career.required_skills.length} key skills</span>
                  </div>
                </div>
                <div className="mt-4 flex gap-2">
                  <Button size="sm" className="flex-1" onClick={() => setActiveCareer(career)}>
                    View Blueprint
                  </Button>
                  <Button size="sm" variant="outline" onClick={() => handleBookmark(career)} aria-label="Bookmark">
                    <Bookmark className="w-4 h-4" />
                  </Button>
                </div>
              </Card>
            ))}
          </div>
        )}

        {/* Career Change Simulator */}
        <Card>
          <div className="flex items-center gap-2 mb-3">
            <ArrowRightLeft className="w-5 h-5 text-brand-600" />
            <h2 className="font-semibold text-base">Career Change Simulator</h2>
          </div>
          <p className="text-xs text-slate-500 mb-4">
            Compare skill overlap and transition time when pivoting between engineering career paths.
          </p>
          <div className="flex flex-wrap items-center gap-3">
            <select
              value={fromSlug}
              onChange={(e) => setFromSlug(e.target.value)}
              className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
            >
              {careers.map((c) => (
                <option key={c.slug} value={c.slug}>{c.title}</option>
              ))}
            </select>
            <span className="text-xs font-semibold text-slate-400">TO</span>
            <select
              value={toSlug}
              onChange={(e) => setToSlug(e.target.value)}
              className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
            >
              {careers.map((c) => (
                <option key={c.slug} value={c.slug}>{c.title}</option>
              ))}
            </select>
            <Button size="sm" onClick={handleSimulate}>Simulate Transition</Button>
          </div>
          {simResult && (
            <div className="mt-4 p-4 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200 dark:border-slate-800 space-y-2 text-sm">
              <div className="flex flex-wrap gap-4">
                <span><strong>Skill Overlap:</strong> {simResult.skill_overlap_pct}%</span>
                <span><strong>Est. Upskilling Time:</strong> ~{simResult.estimated_transition_weeks} weeks</span>
                <span><strong>Max Entry Salary Delta:</strong> {simResult.salary_delta_max_lpa >= 0 ? "+" : ""}₹{simResult.salary_delta_max_lpa} LPA</span>
              </div>
              <p className="text-xs text-slate-600 dark:text-slate-400">
                <strong>Transferable:</strong> {simResult.transferable_skills.join(", ") || "Foundational engineering mindset"}
              </p>
              <p className="text-xs text-slate-600 dark:text-slate-400">
                <strong>New Skills Needed:</strong> {simResult.new_skills_needed.map((s) => `${s.name} (${s.required_level})`).join(", ") || "None"}
              </p>
            </div>
          )}
        </Card>

        {/* Career Detail Modal */}
        <Modal
          open={Boolean(activeCareer)}
          title={activeCareer?.title || ""}
          onClose={() => setActiveCareer(null)}
        >
          {activeCareer && (
            <div className="space-y-4 text-sm">
              <p className="text-slate-600 dark:text-slate-300">{activeCareer.summary}</p>
              <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 text-xs">
                <strong>Salary Range ({activeCareer.salary_location_context}):</strong> ₹{activeCareer.salary_min_lpa}–{activeCareer.salary_max_lpa} LPA · Status: {activeCareer.provenance.data_status} (Verified {activeCareer.provenance.last_verified_date})
              </div>
              <div>
                <h4 className="font-semibold mb-1">Key Responsibilities</h4>
                <ul className="list-disc pl-5 text-xs space-y-1 text-slate-600 dark:text-slate-400">
                  {activeCareer.responsibilities.map((r) => <li key={r}>{r}</li>)}
                </ul>
              </div>
              <div>
                <h4 className="font-semibold mb-1">Required Technical Skills</h4>
                <div className="flex flex-wrap gap-1.5">
                  {activeCareer.required_skills.map((s) => (
                    <Badge key={s.skill_id} variant={s.is_mandatory ? "blue" : "slate"}>
                      {s.name} ({s.required_level})
                    </Badge>
                  ))}
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div>
                  <h4 className="font-semibold mb-1">Languages</h4>
                  <p className="text-slate-600 dark:text-slate-400">{activeCareer.programming_languages.join(", ")}</p>
                </div>
                <div>
                  <h4 className="font-semibold mb-1">Tools & Tech</h4>
                  <p className="text-slate-600 dark:text-slate-400">{activeCareer.tools_technologies.join(", ")}</p>
                </div>
              </div>
              <div className="text-xs">
                <h4 className="font-semibold mb-1 flex items-center gap-1"><TrendingUp className="w-4 h-4 text-brand-600" /> Growth Outlook</h4>
                <p className="text-slate-600 dark:text-slate-400">{activeCareer.growth_outlook}</p>
              </div>
              <div className="pt-2 flex justify-end gap-2">
                <Link to={`/skill-gap?career=${activeCareer.slug}`}>
                  <Button size="sm">Analyze Skill Gap</Button>
                </Link>
              </div>
            </div>
          )}
        </Modal>
      </div>
    </AppShell>
  );
};
