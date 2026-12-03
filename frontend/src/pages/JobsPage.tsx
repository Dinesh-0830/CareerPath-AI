import React, { useEffect, useState } from "react";
import { Briefcase, CalendarClock, ExternalLink, MapPin, Search, Sparkles } from "lucide-react";
import { apiRequest } from "@/services/api";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, EmptyState, LoadingState, Modal } from "@/components/ui/Common";

interface JobItem {
  id: string;
  title: string;
  company_name: string;
  listing_type: "job" | "internship";
  location: string;
  work_mode: string;
  experience_level: string;
  eligible_branches: string[];
  required_skills: string[];
  eligibility: string;
  compensation_display: string;
  application_deadline: string;
  apply_url: string;
  description: string;
  fit_score?: number | null;
  application_status?: string | null;
  provenance: { data_status: string; last_verified_date?: string };
}

export const JobsPage: React.FC = () => {
  const { user } = useAuth();
  const { showToast } = useToast();
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [listingType, setListingType] = useState("");
  const [branch, setBranch] = useState("");
  const [workMode, setWorkMode] = useState("");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [matchReport, setMatchReport] = useState<{
    job_title: string;
    company_name: string;
    job_match_score: number;
    matching_skills: string[];
    missing_skills: string[];
    qualification_match: string;
    experience_gap: string;
    score_calculation: Record<string, number>;
    recommended_improvements: string[];
    disclaimer: string;
  } | null>(null);

  const analyzeMatch = async (jobId: string) => {
    if (!user) return showToast("Sign in required", "Sign in to run Job Match Analyzer.", "info");
    try {
      const res = await apiRequest<typeof matchReport>(`/api/prep/job-match/${jobId}`);
      setMatchReport(res);
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const loadJobs = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (listingType) params.set("listing_type", listingType);
      if (branch) params.set("branch", branch);
      if (workMode) params.set("work_mode", workMode);
      if (search.trim()) params.set("search", search.trim());
      const res = await apiRequest<JobItem[]>(`/api/jobs?${params.toString()}`);
      setJobs(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadJobs();
  }, [listingType, branch, workMode]);

  const updateApplication = async (jobId: string, status: string) => {
    if (!user) {
      showToast("Sign in required", "Sign in to track job applications.", "info");
      return;
    }
    try {
      await apiRequest("/api/jobs/applications", {
        method: "POST",
        body: JSON.stringify({ job_id: jobId, status }),
      });
      setJobs((prev) => prev.map((j) => (j.id === jobId ? { ...j, application_status: status } : j)));
      showToast("Tracker Updated", `Marked listing as "${status}".`, "success");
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
              <Briefcase className="w-6 h-6 text-brand-600" /> Jobs & Internships Finder
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Seeded demo opportunities matched to your branch & skills, with application status tracking.
            </p>
          </div>
          <Badge variant="amber">Seeded Demo Listings + Official Career Links</Badge>
        </div>

        <Card className="flex flex-wrap gap-3 items-center">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && loadJobs()}
              placeholder="Search title, company, or skill..."
              className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
            />
          </div>
          <select
            value={listingType}
            onChange={(e) => setListingType(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">Jobs & Internships</option>
            <option value="job">Full-Time Jobs</option>
            <option value="internship">Internships</option>
          </select>
          <select
            value={branch}
            onChange={(e) => setBranch(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">All Branches</option>
            {["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL"].map((b) => (
              <option key={b} value={b}>{b}</option>
            ))}
          </select>
          <select
            value={workMode}
            onChange={(e) => setWorkMode(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">All Work Modes</option>
            <option value="Onsite">Onsite</option>
            <option value="Hybrid">Hybrid</option>
            <option value="Remote">Remote</option>
          </select>
          <Button size="sm" onClick={loadJobs}>Search</Button>
        </Card>

        {loading ? (
          <LoadingState message="Loading jobs & internships..." />
        ) : jobs.length === 0 ? (
          <EmptyState title="No listings match your filters" description="Try clearing branch or work mode filters." />
        ) : (
          <div className="space-y-4">
            {jobs.map((job) => (
              <Card key={job.id} className="space-y-3">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge variant={job.listing_type === "internship" ? "cyan" : "blue"}>
                        {job.listing_type}
                      </Badge>
                      <Badge variant="slate">{job.work_mode}</Badge>
                      <Badge variant="amber">{job.provenance.data_status}</Badge>
                      {job.fit_score != null && (
                        <Badge variant="green">{job.fit_score}% Profile Match</Badge>
                      )}
                    </div>
                    <h3 className="text-lg font-bold mt-2">{job.title}</h3>
                    <p className="text-sm font-medium text-brand-600 dark:text-accent-400">{job.company_name}</p>
                  </div>
                  <div className="text-left sm:text-right text-xs space-y-1">
                    <p className="font-semibold text-emerald-600 dark:text-emerald-400 text-sm">
                      {job.compensation_display}
                    </p>
                    <p className="flex items-center sm:justify-end gap-1 text-slate-500">
                      <MapPin className="w-3.5 h-3.5" /> {job.location}
                    </p>
                    <p className="flex items-center sm:justify-end gap-1 text-slate-500">
                      <CalendarClock className="w-3.5 h-3.5" /> Deadline: {job.application_deadline}
                    </p>
                  </div>
                </div>

                <p className="text-xs text-slate-600 dark:text-slate-400">{job.description} · {job.eligibility}</p>

                <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100 dark:border-slate-800">
                  <div className="flex flex-wrap gap-1.5">
                    {job.required_skills.map((s) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-slate-100 dark:bg-navy-800 text-[11px]">{s}</span>
                    ))}
                  </div>
                  <div className="flex items-center gap-2">
                    <select
                      value={job.application_status || ""}
                      onChange={(e) => e.target.value && updateApplication(job.id, e.target.value)}
                      className="px-2.5 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs"
                    >
                      <option value="">Track Status...</option>
                      <option value="saved">Saved</option>
                      <option value="applied">Applied</option>
                      <option value="shortlisted">Shortlisted</option>
                      <option value="offer">Offer</option>
                      <option value="rejected">Rejected</option>
                    </select>
                    <Button size="sm" variant="outline" onClick={() => analyzeMatch(job.id)}>
                      <Sparkles className="w-3.5 h-3.5" /> Match Analyzer
                    </Button>
                    <a href={job.apply_url} target="_blank" rel="noreferrer">
                      <Button size="sm">
                        Official Careers <ExternalLink className="w-3.5 h-3.5" />
                      </Button>
                    </a>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}

        <Modal open={Boolean(matchReport)} title={matchReport ? `Job Match Analyzer — ${matchReport.job_title}` : ""} onClose={() => setMatchReport(null)}>
          {matchReport && (
            <div className="space-y-3 text-xs">
              <div className="p-3 rounded-xl bg-brand-50 dark:bg-brand-950/40 flex items-center justify-between">
                <span className="font-bold text-sm">{matchReport.company_name}</span>
                <span className="text-xl font-extrabold text-brand-600">{matchReport.job_match_score}% Match</span>
              </div>
              <p><strong>Qualification Match:</strong> {matchReport.qualification_match}</p>
              <p><strong>Experience Fit:</strong> {matchReport.experience_gap}</p>
              <div>
                <strong>Matching Skills:</strong>{" "}
                {matchReport.matching_skills.length > 0 ? matchReport.matching_skills.join(", ") : "None yet"}
              </div>
              <div>
                <strong>Missing Skills:</strong>{" "}
                {matchReport.missing_skills.length > 0 ? matchReport.missing_skills.join(", ") : "None"}
              </div>
              <div>
                <strong>Score Formula:</strong> Skill Overlap {matchReport.score_calculation.skill_overlap_55pct}% (55%) · Branch {matchReport.score_calculation.branch_qualification_25pct}% (25%) · Year/Exp {matchReport.score_calculation.experience_year_20pct}% (20%)
              </div>
              <ul className="list-disc pl-5 space-y-0.5">{matchReport.recommended_improvements.map((i) => <li key={i}>{i}</li>)}</ul>
              <p className="text-[11px] text-slate-400">{matchReport.disclaimer}</p>
            </div>
          )}
        </Modal>
      </div>
    </AppShell>
  );
};
