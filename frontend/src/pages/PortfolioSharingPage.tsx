import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { Award, CheckCircle2, Copy, Eye, Lock, Share2, ShieldCheck, Trash2 } from "lucide-react";
import { apiRequest } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface PassportData {
  public_slug: string;
  is_public: boolean;
  full_name: string;
  headline: string;
  branch: string;
  show_academics: boolean;
  show_projects: boolean;
  show_certifications: boolean;
  show_internships: boolean;
  academics?: { college?: string; degree: string; current_year: number; graduation_year: number; cgpa?: number } | null;
  skills: Array<{ name: string; level: string }>;
  projects: string[];
  certifications: string[];
  internships: string[];
  achievements: string[];
  competitions: string[];
  milestones: string[];
}

interface ShareRecord {
  id: string;
  share_token: string;
  viewer_label: string;
  viewer_role: "parent" | "faculty";
  permissions: string[];
  is_active: boolean;
  created_at: string;
}

export const PortfolioSharingPage: React.FC = () => {
  const { showToast } = useToast();
  const [tab, setTab] = useState<"passport" | "sharing">("passport");
  const [loading, setLoading] = useState(true);

  const [passport, setPassport] = useState<PassportData | null>(null);
  const [headline, setHeadline] = useState("");
  const [slug, setSlug] = useState("");
  const [isPublic, setIsPublic] = useState(false);
  const [showAcad, setShowAcad] = useState(true);
  const [showProj, setShowProj] = useState(true);
  const [showCerts, setShowCerts] = useState(true);
  const [showInterns, setShowInterns] = useState(true);
  const [competitionsText, setCompetitionsText] = useState("");
  const [milestonesText, setMilestonesText] = useState("");

  const [shares, setShares] = useState<ShareRecord[]>([]);
  const [viewerLabel, setViewerLabel] = useState("");
  const [viewerRole, setViewerRole] = useState<"parent" | "faculty">("faculty");
  const [perms, setPerms] = useState<string[]>(["learning_progress", "projects", "roadmap", "skills", "reports"]);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [p, s] = await Promise.all([
        apiRequest<PassportData>("/api/student-services/passport"),
        apiRequest<ShareRecord[]>("/api/student-services/progress-shares"),
      ]);
      setPassport(p);
      setHeadline(p.headline);
      setSlug(p.public_slug);
      setIsPublic(p.is_public);
      setShowAcad(p.show_academics);
      setShowProj(p.show_projects);
      setShowCerts(p.show_certifications);
      setShowInterns(p.show_internships);
      setCompetitionsText(p.competitions.join("\n"));
      setMilestonesText(p.milestones.join("\n"));
      setShares(s);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const savePassport = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const updated = await apiRequest<PassportData>("/api/student-services/passport", {
        method: "PUT",
        body: JSON.stringify({
          is_public: isPublic,
          public_slug: slug.trim(),
          headline: headline.trim(),
          show_academics: showAcad,
          show_projects: showProj,
          show_certifications: showCerts,
          show_internships: showInterns,
          competitions: competitionsText.split("\n").map((x) => x.trim()).filter(Boolean),
          milestones: milestonesText.split("\n").map((x) => x.trim()).filter(Boolean),
        }),
      });
      setPassport(updated);
      showToast("Passport Saved", updated.is_public ? "Public portfolio link active." : "Portfolio saved privately.", "success");
    } catch (err) {
      showToast("Save Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const createShare = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiRequest("/api/student-services/progress-shares", {
        method: "POST",
        body: JSON.stringify({ viewer_label: viewerLabel, viewer_role: viewerRole, permissions: perms }),
      });
      setViewerLabel("");
      showToast("Share Link Created", "Parent/Faculty progress link generated.", "success");
      await loadAll();
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const revokeShare = async (id: string) => {
    await apiRequest(`/api/student-services/progress-shares/${id}`, { method: "DELETE" });
    showToast("Access Revoked", "That share link can no longer view your progress.", "info");
    await loadAll();
  };

  const togglePerm = (p: string) => {
    setPerms((prev) => (prev.includes(p) ? prev.filter((x) => x !== p) : [...prev, p]));
  };

  const copyLink = (path: string) => {
    const full = `${window.location.origin}${path}`;
    navigator.clipboard?.writeText(full).catch(() => {});
    showToast("Link Copied", full, "info");
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <Award className="w-6 h-6 text-brand-600" /> Digital Achievement Passport & Progress Sharing
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Manage your shareable public portfolio and student-controlled Parent/Faculty progress links.
            </p>
          </div>
          <div className="flex gap-2">
            <Button size="sm" variant={tab === "passport" ? "primary" : "outline"} onClick={() => setTab("passport")}>
              Achievement Passport
            </Button>
            <Button size="sm" variant={tab === "sharing" ? "primary" : "outline"} onClick={() => setTab("sharing")}>
              <Share2 className="w-4 h-4" /> Parent / Faculty View
            </Button>
          </div>
        </div>

        {loading ? (
          <LoadingState message="Loading portfolio & privacy controls..." />
        ) : tab === "passport" && passport ? (
          <div className="grid lg:grid-cols-2 gap-6">
            <Card>
              <h2 className="font-semibold mb-4">Privacy & Portfolio Configuration</h2>
              <form onSubmit={savePassport} className="space-y-3 text-sm">
                <div>
                  <label className="block text-xs font-medium mb-1">Portfolio Headline</label>
                  <input value={headline} onChange={(e) => setHeadline(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Public URL Slug (lowercase, hyphens)</label>
                  <input value={slug} onChange={(e) => setSlug(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs pt-1">
                  <label className="flex items-center gap-2"><input type="checkbox" checked={isPublic} onChange={(e) => setIsPublic(e.target.checked)} /> Enable Public Portfolio Link</label>
                  <label className="flex items-center gap-2"><input type="checkbox" checked={showAcad} onChange={(e) => setShowAcad(e.target.checked)} /> Show Academics</label>
                  <label className="flex items-center gap-2"><input type="checkbox" checked={showProj} onChange={(e) => setShowProj(e.target.checked)} /> Show Projects</label>
                  <label className="flex items-center gap-2"><input type="checkbox" checked={showCerts} onChange={(e) => setShowCerts(e.target.checked)} /> Show Certifications</label>
                  <label className="flex items-center gap-2"><input type="checkbox" checked={showInterns} onChange={(e) => setShowInterns(e.target.checked)} /> Show Internships</label>
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Competitions (one per line)</label>
                  <textarea rows={2} value={competitionsText} onChange={(e) => setCompetitionsText(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs" />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Learning Milestones (one per line)</label>
                  <textarea rows={2} value={milestonesText} onChange={(e) => setMilestonesText(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs" />
                </div>
                <div className="flex gap-2 pt-2">
                  <Button type="submit" className="flex-1">Save Passport</Button>
                  {passport.is_public && (
                    <Button type="button" variant="outline" onClick={() => copyLink(`/portfolio/${passport.public_slug}`)}>
                      <Copy className="w-4 h-4" /> Copy Link
                    </Button>
                  )}
                </div>
              </form>
            </Card>

            <Card className="space-y-3">
              <div className="flex items-center justify-between">
                <Badge variant={passport.is_public ? "green" : "slate"}>
                  {passport.is_public ? "Public Portfolio Preview" : "Private Mode"}
                </Badge>
                {passport.is_public && (
                  <a href={`/portfolio/${passport.public_slug}`} target="_blank" rel="noreferrer" className="text-xs text-brand-600 hover:underline flex items-center gap-1">
                    <Eye className="w-3.5 h-3.5" /> Open Public View
                  </a>
                )}
              </div>
              <h2 className="text-xl font-bold">{passport.full_name}</h2>
              <p className="text-xs text-brand-600 dark:text-accent-400">{passport.headline} · {passport.branch}</p>
              {passport.academics && (
                <p className="text-xs text-slate-500">
                  {passport.academics.college || "College"} · Year {passport.academics.current_year} · CGPA: {passport.academics.cgpa ?? "N/A"}
                </p>
              )}
              <div>
                <h3 className="text-xs font-semibold uppercase text-slate-500 mb-1">Skills</h3>
                <div className="flex flex-wrap gap-1.5">
                  {passport.skills.map((s) => <Badge key={s.name} variant="blue">{s.name} ({s.level})</Badge>)}
                </div>
              </div>
              {passport.projects.length > 0 && (
                <div className="text-xs">
                  <h3 className="font-semibold uppercase text-slate-500 mb-1">Projects</h3>
                  <ul className="list-disc pl-5">{passport.projects.map((p) => <li key={p}>{p}</li>)}</ul>
                </div>
              )}
              {passport.certifications.length > 0 && (
                <div className="text-xs">
                  <h3 className="font-semibold uppercase text-slate-500 mb-1">Certifications</h3>
                  <ul className="list-disc pl-5">{passport.certifications.map((c) => <li key={c}>{c}</li>)}</ul>
                </div>
              )}
            </Card>
          </div>
        ) : (
          <div className="grid lg:grid-cols-3 gap-6">
            <Card>
              <h2 className="font-semibold mb-3 flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-brand-600" /> Share Progress with Parent / Faculty
              </h2>
              <form onSubmit={createShare} className="space-y-3 text-sm">
                <input
                  required
                  value={viewerLabel}
                  onChange={(e) => setViewerLabel(e.target.value)}
                  placeholder="Recipient label (e.g. Dr. Rao - Faculty Advisor)"
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950"
                />
                <select value={viewerRole} onChange={(e) => setViewerRole(e.target.value as "parent" | "faculty")} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                  <option value="faculty">Faculty Mentor / Advisor</option>
                  <option value="parent">Parent / Guardian</option>
                </select>
                <div className="space-y-1.5 text-xs">
                  <p className="font-semibold">Allowed Sections:</p>
                  {["learning_progress", "projects", "roadmap", "skills", "reports"].map((p) => (
                    <label key={p} className="flex items-center gap-2">
                      <input type="checkbox" checked={perms.includes(p)} onChange={() => togglePerm(p)} />
                      <span className="capitalize">{p.replace(/_/g, " ")}</span>
                    </label>
                  ))}
                </div>
                <Button type="submit" className="w-full">Generate Scoped Share Link</Button>
              </form>
            </Card>

            <div className="lg:col-span-2 space-y-3">
              {shares.map((s) => (
                <Card key={s.id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <Badge variant="blue">{s.viewer_role}</Badge>
                      <Badge variant={s.is_active ? "green" : "rose"}>{s.is_active ? "Active" : "Revoked"}</Badge>
                    </div>
                    <h3 className="font-bold text-sm mt-1">{s.viewer_label}</h3>
                    <p className="text-xs text-slate-500">Permissions: {s.permissions.join(", ")}</p>
                  </div>
                  {s.is_active && (
                    <div className="flex gap-2">
                      <Button size="sm" variant="outline" onClick={() => copyLink(`/shared-progress/${s.share_token}`)}>
                        <Copy className="w-4 h-4" /> Copy Link
                      </Button>
                      <a href={`/shared-progress/${s.share_token}`} target="_blank" rel="noreferrer">
                        <Button size="sm" variant="secondary">Preview</Button>
                      </a>
                      <Button size="sm" variant="danger" onClick={() => revokeShare(s.id)}>
                        <Trash2 className="w-4 h-4" /> Revoke
                      </Button>
                    </div>
                  )}
                </Card>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
};

export const PublicPassportViewPage: React.FC = () => {
  const { slug } = useParams();
  const [data, setData] = useState<PassportData | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<PassportData>(`/api/student-services/passport/public/${slug}`)
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Portfolio unavailable"));
  }, [slug]);

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-navy-950 p-6 sm:p-10">
      <div className="max-w-3xl mx-auto">
        {error ? (
          <Card className="text-center py-12">
            <Lock className="w-8 h-8 text-slate-400 mx-auto mb-2" />
            <h1 className="font-bold text-lg">Portfolio Private or Not Found</h1>
            <p className="text-sm text-slate-500 mt-1">{error}</p>
          </Card>
        ) : !data ? (
          <LoadingState message="Loading Achievement Passport..." />
        ) : (
          <Card className="space-y-5 p-8">
            <div>
              <Badge variant="cyan">Digital Achievement Passport</Badge>
              <h1 className="text-3xl font-extrabold mt-2">{data.full_name}</h1>
              <p className="text-sm text-brand-600 font-medium">{data.headline} · {data.branch}</p>
            </div>
            {data.academics && (
              <p className="text-xs text-slate-500">
                {data.academics.college} · {data.academics.degree} (Year {data.academics.current_year}) · CGPA {data.academics.cgpa ?? "N/A"}
              </p>
            )}
            <div>
              <h2 className="font-semibold text-sm mb-2">Verified & Self-Tracked Skills</h2>
              <div className="flex flex-wrap gap-1.5">
                {data.skills.map((s) => <Badge key={s.name} variant="blue">{s.name} ({s.level})</Badge>)}
              </div>
            </div>
            {data.projects.length > 0 && (
              <div>
                <h2 className="font-semibold text-sm mb-1">Projects</h2>
                <ul className="list-disc pl-5 text-sm space-y-1">{data.projects.map((p) => <li key={p}>{p}</li>)}</ul>
              </div>
            )}
            {data.certifications.length > 0 && (
              <div>
                <h2 className="font-semibold text-sm mb-1">Certifications</h2>
                <ul className="list-disc pl-5 text-sm space-y-1">{data.certifications.map((c) => <li key={c}>{c}</li>)}</ul>
              </div>
            )}
          </Card>
        )}
      </div>
    </div>
  );
};

export const SharedProgressViewPage: React.FC = () => {
  const { token } = useParams();
  const [data, setData] = useState<Record<string, any> | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest<Record<string, any>>(`/api/student-services/progress-shares/view/${token}`)
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Share link revoked or invalid."));
  }, [token]);

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-navy-950 p-6 sm:p-10">
      <div className="max-w-3xl mx-auto">
        {error ? (
          <Card className="text-center py-12">
            <Lock className="w-8 h-8 text-rose-500 mx-auto mb-2" />
            <h1 className="font-bold text-lg">Access Revoked or Invalid</h1>
            <p className="text-sm text-slate-500 mt-1">{error}</p>
          </Card>
        ) : !data ? (
          <LoadingState message="Loading shared student progress..." />
        ) : (
          <Card className="space-y-4 p-8">
            <div className="flex items-center justify-between">
              <Badge variant="blue">{data.viewer_role} Read-Only View</Badge>
              <span className="text-xs text-slate-500">Shared with: {data.viewer_label}</span>
            </div>
            <h1 className="text-2xl font-bold">{data.student_name} — Progress Report</h1>
            <p className="text-sm text-slate-500">{data.branch} · Year {data.academic_year}</p>
            {data.learning_progress && (
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-sm">
                <strong>Learning Progress:</strong> {data.learning_progress.courses_completed}/{data.learning_progress.courses_tracked} courses completed · {data.learning_progress.weekly_learning_hours} hrs/week target
              </div>
            )}
            {data.roadmap && (
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-sm">
                <strong>Roadmap ({data.roadmap.title}):</strong> {data.roadmap.completed_steps}/{data.roadmap.total_steps} milestones completed
              </div>
            )}
            {data.projects && (
              <div>
                <h2 className="font-semibold text-sm mb-1">Projects</h2>
                <ul className="space-y-1 text-sm">
                  {data.projects.map((p: { title: string; status: string }) => (
                    <li key={p.title} className="flex items-center gap-2">
                      <CheckCircle2 className="w-4 h-4 text-emerald-500" /> {p.title} ({p.status})
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </Card>
        )}
      </div>
    </div>
  );
};
