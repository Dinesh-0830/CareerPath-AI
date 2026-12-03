import React, { useEffect, useState } from "react";
import { Award, ExternalLink, GraduationCap, Landmark, ShieldCheck } from "lucide-react";
import { apiRequest } from "@/services/api";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface ExamItem {
  id: string;
  name: string;
  category: "higher_studies" | "government_jobs";
  sub_category: string;
  conducting_body: string;
  eligible_branches: string[];
  eligibility: string;
  exam_pattern: string;
  application_timeline: string;
  preparation_resources: string[];
  official_url: string;
  provenance: { source_name: string; last_verified_date?: string; data_status: string };
}

interface ScholarshipItem {
  id: string;
  name: string;
  provider: string;
  category: string;
  eligible_branches: string[];
  eligibility_summary: string;
  benefit_amount: string;
  deadline: string;
  official_url: string;
  provenance: { last_verified_date?: string; data_status: string };
}

interface CertItem {
  certification_name: string;
  recommended_for_role: string;
  career_slug: string;
}

export const HigherStudiesPage: React.FC = () => {
  const [tab, setTab] = useState<"higher_studies" | "government_jobs" | "scholarships" | "certifications">(
    "higher_studies"
  );
  const [branch, setBranch] = useState("");
  const [exams, setExams] = useState<ExamItem[]>([]);
  const [scholarships, setScholarships] = useState<ScholarshipItem[]>([]);
  const [certs, setCerts] = useState<CertItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const params = branch ? `?branch=${branch}` : "";
    Promise.all([
      apiRequest<ExamItem[]>(`/api/higher-studies${params}`),
      apiRequest<ScholarshipItem[]>(`/api/scholarships${params}`),
      apiRequest<CertItem[]>("/api/scholarships/certifications"),
    ])
      .then(([ex, sc, ce]) => {
        setExams(ex);
        setScholarships(sc);
        setCerts(ce);
      })
      .finally(() => setLoading(false));
  }, [branch]);

  const filteredExams = exams.filter((e) => e.category === tab);

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <GraduationCap className="w-6 h-6 text-brand-600" /> Higher Studies, Govt Jobs & Scholarships
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              M.Tech, MS, MBA, GATE, PSUs, UPSC ESE, SSC JE, Banking, Scholarships, and Certifications.
            </p>
          </div>
          <select
            value={branch}
            onChange={(e) => setBranch(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 text-sm"
          >
            <option value="">All B.Tech Branches</option>
            {["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"].map((b) => (
              <option key={b} value={b}>{b}</option>
            ))}
          </select>
        </div>

        <div className="flex flex-wrap gap-2">
          <Button size="sm" variant={tab === "higher_studies" ? "primary" : "outline"} onClick={() => setTab("higher_studies")}>
            <GraduationCap className="w-4 h-4" /> Higher Studies (M.Tech / MS / MBA)
          </Button>
          <Button size="sm" variant={tab === "government_jobs" ? "primary" : "outline"} onClick={() => setTab("government_jobs")}>
            <Landmark className="w-4 h-4" /> Govt & PSU Jobs
          </Button>
          <Button size="sm" variant={tab === "scholarships" ? "primary" : "outline"} onClick={() => setTab("scholarships")}>
            <Award className="w-4 h-4" /> Scholarships
          </Button>
          <Button size="sm" variant={tab === "certifications" ? "primary" : "outline"} onClick={() => setTab("certifications")}>
            <ShieldCheck className="w-4 h-4" /> Certifications Finder
          </Button>
        </div>

        {loading ? (
          <LoadingState message="Loading exam and scholarship guides..." />
        ) : (tab === "higher_studies" || tab === "government_jobs") ? (
          <div className="grid md:grid-cols-2 gap-5">
            {filteredExams.map((e) => (
              <Card key={e.id} className="space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <Badge variant="blue">{e.sub_category}</Badge>
                  <span className="text-[11px] text-slate-400">
                    Verified: {e.provenance.last_verified_date} · {e.provenance.data_status}
                  </span>
                </div>
                <h3 className="text-lg font-bold">{e.name}</h3>
                <p className="text-xs text-brand-600 dark:text-accent-400 font-medium">{e.conducting_body}</p>
                <div className="text-xs space-y-1.5 text-slate-600 dark:text-slate-300">
                  <p><strong>Eligibility:</strong> {e.eligibility}</p>
                  <p><strong>Exam Pattern:</strong> {e.exam_pattern}</p>
                  <p><strong>Timeline:</strong> {e.application_timeline}</p>
                  <p><strong>Prep Resources:</strong> {e.preparation_resources.join(" · ")}</p>
                </div>
                <div className="flex flex-wrap gap-1 pt-1">
                  {e.eligible_branches.slice(0, 6).map((b) => (
                    <span key={b} className="px-2 py-0.5 rounded bg-slate-100 dark:bg-navy-800 text-[11px]">{b}</span>
                  ))}
                </div>
                <a href={e.official_url} target="_blank" rel="noreferrer" className="inline-block pt-1">
                  <Button size="sm" variant="outline">
                    Official Portal <ExternalLink className="w-3.5 h-3.5" />
                  </Button>
                </a>
              </Card>
            ))}
          </div>
        ) : tab === "scholarships" ? (
          <div className="grid md:grid-cols-2 gap-5">
            {scholarships.map((s) => (
              <Card key={s.id} className="space-y-3">
                <div className="flex items-center justify-between">
                  <Badge variant="cyan">{s.category}</Badge>
                  <span className="text-xs font-semibold text-emerald-600">{s.benefit_amount}</span>
                </div>
                <h3 className="text-lg font-bold">{s.name}</h3>
                <p className="text-xs text-slate-500">{s.provider} · Deadline: {s.deadline}</p>
                <p className="text-xs text-slate-600 dark:text-slate-300">{s.eligibility_summary}</p>
                <a href={s.official_url} target="_blank" rel="noreferrer" className="inline-block">
                  <Button size="sm" variant="outline">
                    Official Notification <ExternalLink className="w-3.5 h-3.5" />
                  </Button>
                </a>
              </Card>
            ))}
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {certs.map((c) => (
              <Card key={c.certification_name}>
                <Badge variant="green">Industry Certification</Badge>
                <h3 className="font-bold text-sm mt-2">{c.certification_name}</h3>
                <p className="text-xs text-slate-500 mt-1">Recommended for: {c.recommended_for_role}</p>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
};
