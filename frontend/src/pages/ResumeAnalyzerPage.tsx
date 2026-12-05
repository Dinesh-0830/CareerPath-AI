import React, { useEffect, useState } from "react";
import { Download, FileSearch, FileText, Sparkles, Trash2, UploadCloud } from "lucide-react";
import { apiRequest, buildApiUrl, getStoredToken } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, EmptyState, LoadingState } from "@/components/ui/Common";

interface ResumeAnalysisItem {
  resume_id: string;
  original_filename: string;
  target_role_name?: string | null;
  overall_score: number;
  completeness_score: number;
  ats_score: number;
  parsed_info: { emails: string[]; github: string[]; word_count: number };
  detected_skills: Array<{ skill_name: string }>;
  missing_skills: string[];
  grammar_suggestions: string[];
  improvement_suggestions: string[];
}

interface BuiltResume {
  id: string;
  title: string;
  template_name: "modern_navy" | "classic_ats" | "executive_minimal";
  target_career_slug?: string | null;
  sections: {
    full_name: string;
    email: string;
    phone: string;
    location: string;
    summary: string;
    education: Array<{ degree: string; institution: string; year: string; score: string }>;
    skills: string[];
    projects: string[];
    internships: string[];
    certifications: string[];
  };
  ats_suggestions: string[];
}

interface JDDecoded {
  extracted_role: string;
  summary: string;
  required_skills: string[];
  preferred_skills: string[];
  qualifications: string;
  experience_requirements: string;
  responsibilities: string[];
  tools_and_technologies: string[];
  missing_skills: string[];
  learning_recommendations: Array<{ title: string; provider: string; url: string }>;
  resume_suggestions: string[];
}

export const ResumeAnalyzerPage: React.FC = () => {
  const { showToast } = useToast();
  const [tab, setTab] = useState<"analyzer" | "builder" | "jd">("analyzer");

  const [resumes, setResumes] = useState<ResumeAnalysisItem[]>([]);
  const [careers, setCareers] = useState<Array<{ slug: string; title: string }>>([]);
  const [targetSlug, setTargetSlug] = useState("full-stack-developer");
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [loading, setLoading] = useState(true);

  // Resume Builder State
  const [builtResumes, setBuiltResumes] = useState<BuiltResume[]>([]);
  const [activeBuiltId, setActiveBuiltId] = useState<string | null>(null);
  const [bTitle, setBTitle] = useState("My B.Tech Resume");
  const [bTemplate, setBTemplate] = useState<"modern_navy" | "classic_ats" | "executive_minimal">("modern_navy");
  const [bCareerSlug, setBCareerSlug] = useState("full-stack-developer");
  const [bFullName, setBFullName] = useState("");
  const [bEmail, setBEmail] = useState("");
  const [bPhone, setBPhone] = useState("");
  const [bLoc, setBLoc] = useState("");
  const [bSummary, setBSummary] = useState("");
  const [bSkills, setBSkills] = useState("");
  const [bProjects, setBProjects] = useState("");
  const [bInternships, setBInternships] = useState("");
  const [bCerts, setBCerts] = useState("");
  const [bEducation, setBEducation] = useState<Array<{ degree: string; institution: string; year: string; score: string }>>([]);
  const [bTips, setBTips] = useState<string[]>([]);
  const [defaultSections, setDefaultSections] = useState<BuiltResume["sections"] | null>(null);

  const loadBuiltIntoForm = (sec: BuiltResume["sections"], meta?: BuiltResume) => {
    if (meta) {
      setActiveBuiltId(meta.id);
      setBTitle(meta.title);
      setBTemplate(meta.template_name);
      if (meta.target_career_slug) setBCareerSlug(meta.target_career_slug);
      setBTips(meta.ats_suggestions || []);
    } else {
      setActiveBuiltId(null);
      setBTitle("My B.Tech Resume");
      setBTemplate("modern_navy");
      setBTips([]);
    }
    setBFullName(sec.full_name || "");
    setBEmail(sec.email || "");
    setBPhone(sec.phone || "");
    setBLoc(sec.location || "");
    setBSummary(sec.summary || "");
    setBEducation(sec.education || []);
    setBSkills((sec.skills || []).join(", "));
    setBProjects((sec.projects || []).join("\n"));
    setBInternships((sec.internships || []).join("\n"));
    setBCerts((sec.certifications || []).join("\n"));
  };

  // JD Decoder State
  const [jdText, setJdText] = useState("");
  const [jdFile, setJdFile] = useState<File | null>(null);
  const [jdDecoded, setJdDecoded] = useState<JDDecoded | null>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [rRes, cRes, bRes] = await Promise.all([
        apiRequest<ResumeAnalysisItem[]>("/api/resumes"),
        apiRequest<{ items: Array<{ slug: string; title: string }> }>("/api/careers?page_size=50"),
        apiRequest<{ default_sections: BuiltResume["sections"]; resumes: BuiltResume[] }>("/api/prep/resume-builder"),
      ]);
      setResumes(rRes);
      setCareers(cRes.items);
      setBuiltResumes(bRes.resumes);
      setDefaultSections(bRes.default_sections);
      if (bRes.resumes[0]) {
        loadBuiltIntoForm(bRes.resumes[0].sections, bRes.resumes[0]);
      } else {
        loadBuiltIntoForm(bRes.default_sections);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return showToast("Select PDF", "Choose a PDF resume first.", "info");
    setUploading(true);
    try {
      const form = new FormData();
      form.append("file", file);
      if (targetSlug) form.append("target_career_slug", targetSlug);
      const res = await apiRequest<ResumeAnalysisItem>("/api/resumes/upload", { method: "POST", body: form, isFormData: true });
      setResumes((prev) => [res, ...prev]);
      setFile(null);
      showToast("Analysis Complete", `ATS Score: ${res.ats_score}/100`, "success");
    } catch (err) {
      showToast("Upload Failed", err instanceof Error ? err.message : "Invalid PDF", "error");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: string) => {
    await apiRequest(`/api/resumes/${id}`, { method: "DELETE" });
    setResumes((prev) => prev.filter((r) => r.resume_id !== id));
    showToast("Deleted", "Resume permanently deleted.", "success");
  };

  const downloadAuthenticatedFile = async (url: string, filename: string) => {
    const token = getStoredToken();
    const res = await fetch(buildApiUrl(url), { headers: token ? { Authorization: `Bearer ${token}` } : {} });
    if (!res.ok) return showToast("Error", "Could not download PDF.", "error");
    const blob = await res.blob();
    const objUrl = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = objUrl;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(objUrl);
  };

  const saveBuiltResume = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiRequest<BuiltResume>("/api/prep/resume-builder", {
        method: "POST",
        body: JSON.stringify({
          resume_id: activeBuiltId,
          title: bTitle,
          template_name: bTemplate,
          target_career_slug: bCareerSlug,
          sections: {
            full_name: bFullName,
            email: bEmail,
            phone: bPhone,
            location: bLoc,
            summary: bSummary,
            education: bEducation,
            skills: bSkills.split(",").map((s) => s.trim()).filter(Boolean),
            projects: bProjects.split("\n").map((s) => s.trim()).filter(Boolean),
            internships: bInternships.split("\n").map((s) => s.trim()).filter(Boolean),
            certifications: bCerts.split("\n").map((s) => s.trim()).filter(Boolean),
          },
        }),
      });
      setActiveBuiltId(res.id);
      setBTips(res.ats_suggestions);
      setBuiltResumes((prev) => [res, ...prev.filter((x) => x.id !== res.id)]);
      showToast("Resume Saved", "Generated & ready for PDF export.", "success");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const decodeJD = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const form = new FormData();
      if (jdText.trim()) form.append("jd_text", jdText.trim());
      if (jdFile) form.append("file", jdFile);
      const res = await apiRequest<JDDecoded>("/api/prep/decode-jd", { method: "POST", body: form, isFormData: true });
      setJdDecoded(res);
      showToast("JD Decoded", `Extracted ${res.required_skills.length} required skills.`, "success");
    } catch (err) {
      showToast("Decoder Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <FileSearch className="w-6 h-6 text-brand-600" /> AI Resume Suite & JD Decoder
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Analyze uploaded PDFs, build multi-template ATS resumes, and decode job descriptions.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button size="sm" variant={tab === "analyzer" ? "primary" : "outline"} onClick={() => setTab("analyzer")}>
              Resume Analyzer
            </Button>
            <Button size="sm" variant={tab === "builder" ? "primary" : "outline"} onClick={() => setTab("builder")}>
              <FileText className="w-4 h-4" /> AI Resume Builder
            </Button>
            <Button size="sm" variant={tab === "jd" ? "primary" : "outline"} onClick={() => setTab("jd")}>
              <Sparkles className="w-4 h-4" /> JD Decoder
            </Button>
          </div>
        </div>

        {loading ? (
          <LoadingState message="Loading resume suite..." />
        ) : tab === "analyzer" ? (
          <div className="space-y-5">
            <Card>
              <form onSubmit={handleUpload} className="grid md:grid-cols-3 gap-4 items-end">
                <div>
                  <label className="block text-xs font-medium mb-1">Resume PDF (Max 5MB)</label>
                  <input type="file" accept="application/pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} className="w-full text-xs" />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Target Role</label>
                  <select value={targetSlug} onChange={(e) => setTargetSlug(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                    <option value="">General B.Tech Check</option>
                    {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
                  </select>
                </div>
                <Button type="submit" loading={uploading}><UploadCloud className="w-4 h-4" /> Analyze Resume PDF</Button>
              </form>
            </Card>
            {resumes.length === 0 ? (
              <EmptyState title="No resumes uploaded yet" description="Upload a PDF or use the AI Resume Builder tab to generate one." />
            ) : (
              resumes.map((r) => (
                <Card key={r.resume_id} className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <h3 className="font-bold">{r.original_filename}</h3>
                      <p className="text-xs text-slate-500">Overall {r.overall_score}/100 · ATS {r.ats_score}/100 · Completeness {r.completeness_score}%</p>
                    </div>
                    <div className="flex gap-2">
                      <Button size="sm" variant="outline" onClick={() => downloadAuthenticatedFile(`/api/resumes/${r.resume_id}/report`, `resume_report_${r.resume_id}.pdf`)}>
                        <Download className="w-4 h-4" /> PDF Report
                      </Button>
                      <Button size="sm" variant="danger" onClick={() => handleDelete(r.resume_id)}><Trash2 className="w-4 h-4" /> Delete</Button>
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {r.detected_skills.map((s) => <Badge key={s.skill_name} variant="green">{s.skill_name}</Badge>)}
                    {r.missing_skills.map((s) => <Badge key={s} variant="amber">Missing: {s}</Badge>)}
                  </div>
                </Card>
              ))
            )}
          </div>
        ) : tab === "builder" ? (
          <div className="grid lg:grid-cols-3 gap-6">
            <Card className="lg:col-span-2">
              <form onSubmit={saveBuiltResume} className="space-y-3 text-sm">
                <div className="grid sm:grid-cols-3 gap-3">
                  <input value={bTitle} onChange={(e) => setBTitle(e.target.value)} placeholder="Resume Title" className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <select value={bTemplate} onChange={(e) => setBTemplate(e.target.value as BuiltResume["template_name"])} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                    <option value="modern_navy">Template: Modern Navy</option>
                    <option value="classic_ats">Template: Classic ATS</option>
                    <option value="executive_minimal">Template: Executive Minimal</option>
                  </select>
                  <select value={bCareerSlug} onChange={(e) => setBCareerSlug(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                    {careers.map((c) => <option key={c.slug} value={c.slug}>{c.title}</option>)}
                  </select>
                </div>
                <div className="grid sm:grid-cols-2 gap-3">
                  <input value={bFullName} onChange={(e) => setBFullName(e.target.value)} placeholder="Full Name" className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <input value={bEmail} onChange={(e) => setBEmail(e.target.value)} placeholder="Email" className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <input value={bPhone} onChange={(e) => setBPhone(e.target.value)} placeholder="Phone" className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <input value={bLoc} onChange={(e) => setBLoc(e.target.value)} placeholder="Location" className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                </div>
                <textarea rows={2} value={bSummary} onChange={(e) => setBSummary(e.target.value)} placeholder="Professional Summary" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                <input value={bSkills} onChange={(e) => setBSkills(e.target.value)} placeholder="Skills (comma-separated)" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                <div className="grid sm:grid-cols-3 gap-3 text-xs">
                  <div>
                    <label className="font-medium block mb-1">Projects (one per line)</label>
                    <textarea rows={4} value={bProjects} onChange={(e) => setBProjects(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  </div>
                  <div>
                    <label className="font-medium block mb-1">Internships (one per line)</label>
                    <textarea rows={4} value={bInternships} onChange={(e) => setBInternships(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  </div>
                  <div>
                    <label className="font-medium block mb-1">Certifications (one per line)</label>
                    <textarea rows={4} value={bCerts} onChange={(e) => setBCerts(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  </div>
                </div>
                <div className="flex flex-wrap gap-2 pt-2">
                  <Button type="submit">Save & Generate Resume</Button>
                  {defaultSections && (
                    <Button type="button" variant="secondary" onClick={() => loadBuiltIntoForm(defaultSections)}>
                      New Resume
                    </Button>
                  )}
                  {activeBuiltId && (
                    <Button type="button" variant="outline" onClick={() => downloadAuthenticatedFile(`/api/prep/resume-builder/${activeBuiltId}/pdf`, `${bTemplate}_resume.pdf`)}>
                      <Download className="w-4 h-4" /> Download PDF
                    </Button>
                  )}
                </div>
              </form>
            </Card>
            <Card className="space-y-3 text-xs">
              <h2 className="font-semibold text-base">ATS & Career Tailoring Suggestions</h2>
              {bTips.length > 0 ? (
                <ul className="list-disc pl-5 space-y-1.5 text-slate-600 dark:text-slate-300">{bTips.map((t) => <li key={t}>{t}</li>)}</ul>
              ) : (
                <p className="text-slate-500">Click "Save & Generate Resume" to receive tailored ATS tips and unlock PDF download.</p>
              )}
              {builtResumes.length > 0 && (
                <div className="pt-3 border-t border-slate-200 dark:border-slate-800 space-y-1.5">
                  <p className="font-semibold">Saved Versions:</p>
                  {builtResumes.map((br) => (
                    <button
                      key={br.id}
                      type="button"
                      onClick={() => loadBuiltIntoForm(br.sections, br)}
                      className={`block w-full text-left p-2 rounded-lg transition-colors ${
                        activeBuiltId === br.id
                          ? "bg-brand-50 dark:bg-brand-950/50 border border-brand-300 dark:border-brand-700 font-semibold"
                          : "bg-slate-50 dark:bg-navy-950/60 hover:bg-brand-50 dark:hover:bg-navy-800"
                      }`}
                    >
                      {br.title} ({br.template_name})
                    </button>
                  ))}
                </div>
              )}
            </Card>
          </div>
        ) : (
          <div className="grid lg:grid-cols-2 gap-6">
            <Card>
              <h2 className="font-semibold mb-3">Paste or Upload Job Description</h2>
              <form onSubmit={decodeJD} className="space-y-3 text-sm">
                <textarea rows={8} value={jdText} onChange={(e) => setJdText(e.target.value)} placeholder="Paste full job description here..." className="w-full p-3 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                <input type="file" accept=".txt,.pdf" onChange={(e) => setJdFile(e.target.files?.[0] || null)} className="text-xs" />
                <Button type="submit" className="w-full">Decode Job Description</Button>
              </form>
            </Card>
            <Card>
              {jdDecoded ? (
                <div className="space-y-3 text-xs">
                  <Badge variant="blue">{jdDecoded.extracted_role}</Badge>
                  <p className="text-sm font-medium">{jdDecoded.summary}</p>
                  <p><strong>Experience:</strong> {jdDecoded.experience_requirements} · <strong>Eligibility:</strong> {jdDecoded.qualifications}</p>
                  <div>
                    <p className="font-semibold mb-1">Required Skills Checklist:</p>
                    <div className="flex flex-wrap gap-1.5">
                      {jdDecoded.required_skills.map((s) => <Badge key={s} variant="green">{s}</Badge>)}
                    </div>
                  </div>
                  <div>
                    <p className="font-semibold mb-1">Missing vs Your Profile:</p>
                    <div className="flex flex-wrap gap-1.5">
                      {jdDecoded.missing_skills.length > 0 ? jdDecoded.missing_skills.map((s) => <Badge key={s} variant="amber">{s}</Badge>) : <Badge variant="green">All covered!</Badge>}
                    </div>
                  </div>
                  <div>
                    <p className="font-semibold mb-1">Resume Tailoring Tips:</p>
                    <ul className="list-disc pl-5 space-y-0.5">{jdDecoded.resume_suggestions.map((r) => <li key={r}>{r}</li>)}</ul>
                  </div>
                </div>
              ) : (
                <div className="h-full flex items-center justify-center text-xs text-slate-500">
                  Paste any job description to extract required skills, qualifications, tools, and missing gaps.
                </div>
              )}
            </Card>
          </div>
        )}
      </div>
    </AppShell>
  );
};
