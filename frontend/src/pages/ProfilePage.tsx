import React, { useEffect, useState } from "react";
import { Camera, Plus, Save, Trash2, GitCompare } from "lucide-react";
import { apiRequest, buildApiUrl } from "@/services/api";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import type { Branch } from "@/types";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface SkillCatalogItem {
  id: string;
  name: string;
  category: string;
}

interface StudentSkillItem {
  skill_id: string;
  name: string;
  category: string;
  proficiency_level: "beginner" | "intermediate" | "advanced";
  proficiency_score: number;
}

interface ProfileData {
  full_name: string;
  email: string;
  avatar_url?: string | null;
  preferred_language: "en" | "te";
  phone?: string | null;
  college_name?: string | null;
  degree: string;
  branch?: { code: string; name: string } | null;
  current_year: number;
  graduation_year: number;
  cgpa_or_percentage?: number | null;
  programming_languages: string[];
  preferred_job_roles: string[];
  preferred_locations: string[];
  career_goals?: string | null;
  certifications: string[];
  projects_summary: string[];
  internship_experience: string[];
  achievements: string[];
  weekly_learning_hours: number;
  profile_completion: number;
  interests: string[];
  skills: StudentSkillItem[];
}

export const ProfilePage: React.FC = () => {
  const { refreshUser } = useAuth();
  const { showToast } = useToast();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [branches, setBranches] = useState<Branch[]>([]);
  const [skillsCatalog, setSkillsCatalog] = useState<SkillCatalogItem[]>([]);
  const [profile, setProfile] = useState<ProfileData | null>(null);

  const [fullName, setFullName] = useState("");
  const [branchCode, setBranchCode] = useState("CSE");
  const [collegeName, setCollegeName] = useState("");
  const [phone, setPhone] = useState("");
  const [currentYear, setCurrentYear] = useState(3);
  const [graduationYear, setGraduationYear] = useState(2027);
  const [cgpa, setCgpa] = useState<string>("");
  const [weeklyHours, setWeeklyHours] = useState(12);
  const [careerGoals, setCareerGoals] = useState("");
  const [languagesText, setLanguagesText] = useState("");
  const [rolesText, setRolesText] = useState("");
  const [locationsText, setLocationsText] = useState("");
  const [interestsText, setInterestsText] = useState("");
  const [certsText, setCertsText] = useState("");
  const [projectsText, setProjectsText] = useState("");
  const [internshipsText, setInternshipsText] = useState("");
  const [selectedSkills, setSelectedSkills] = useState<StudentSkillItem[]>([]);
  const [newSkillId, setNewSkillId] = useState("");
  const [newSkillLevel, setNewSkillLevel] = useState<"beginner" | "intermediate" | "advanced">("intermediate");

  const [compareCodes, setCompareCodes] = useState("CSE,ECE,MECH");
  const [comparison, setComparison] = useState<
    Array<{ code: string; name: string; career_count: number; avg_entry_min_lpa: number; avg_entry_max_lpa: number; top_roles: string[] }>
  >([]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [p, b, s] = await Promise.all([
        apiRequest<ProfileData>("/api/students/profile"),
        apiRequest<Branch[]>("/api/branches"),
        apiRequest<SkillCatalogItem[]>("/api/skills"),
      ]);
      setProfile(p);
      setBranches(b);
      setSkillsCatalog(s);
      setFullName(p.full_name);
      setBranchCode(p.branch?.code || "CSE");
      setCollegeName(p.college_name || "");
      setPhone(p.phone || "");
      setCurrentYear(p.current_year);
      setGraduationYear(p.graduation_year);
      setCgpa(p.cgpa_or_percentage != null ? String(p.cgpa_or_percentage) : "");
      setWeeklyHours(p.weekly_learning_hours || 12);
      setCareerGoals(p.career_goals || "");
      setLanguagesText(p.programming_languages.join(", "));
      setRolesText(p.preferred_job_roles.join(", "));
      setLocationsText(p.preferred_locations.join(", "));
      setInterestsText(p.interests.join(", "));
      setCertsText(p.certifications.join("\n"));
      setProjectsText(p.projects_summary.join("\n"));
      setInternshipsText(p.internship_experience.join("\n"));
      setSelectedSkills(p.skills);
      if (s.length > 0) setNewSkillId(s[0].id);
    } catch (err) {
      showToast("Error loading profile", err instanceof Error ? err.message : "Failed", "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, []);

  const splitComma = (text: string) =>
    text
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

  const splitLines = (text: string) =>
    text
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);

  const handleAddSkill = () => {
    const item = skillsCatalog.find((s) => s.id === newSkillId);
    if (!item) return;
    if (selectedSkills.some((s) => s.skill_id === item.id)) {
      showToast("Already added", `${item.name} is already in your skill list.`, "info");
      return;
    }
    const scoreMap = { beginner: 40, intermediate: 70, advanced: 90 };
    setSelectedSkills((prev) => [
      ...prev,
      {
        skill_id: item.id,
        name: item.name,
        category: item.category,
        proficiency_level: newSkillLevel,
        proficiency_score: scoreMap[newSkillLevel],
      },
    ]);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updated = await apiRequest<ProfileData>("/api/students/profile", {
        method: "PUT",
        body: JSON.stringify({
          full_name: fullName,
          branch_code: branchCode,
          college_name: collegeName || null,
          phone: phone || null,
          current_year: currentYear,
          graduation_year: graduationYear,
          cgpa_or_percentage: cgpa ? Number(cgpa) : null,
          weekly_learning_hours: weeklyHours,
          career_goals: careerGoals,
          programming_languages: splitComma(languagesText),
          preferred_job_roles: splitComma(rolesText),
          preferred_locations: splitComma(locationsText),
          interests: splitComma(interestsText),
          certifications: splitLines(certsText),
          projects_summary: splitLines(projectsText),
          internship_experience: splitLines(internshipsText),
          skills: selectedSkills.map((s) => ({
            skill_id: s.skill_id,
            proficiency_level: s.proficiency_level,
            proficiency_score: s.proficiency_score,
          })),
        }),
      });
      setProfile(updated);
      await refreshUser();
      showToast("Profile Saved", `Profile completeness: ${updated.profile_completion}%`, "success");
    } catch (err) {
      showToast("Save Failed", err instanceof Error ? err.message : "Could not save profile", "error");
    } finally {
      setSaving(false);
    }
  };

  const handleAvatarUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await apiRequest<{ avatar_url: string }>("/api/students/avatar", {
        method: "POST",
        body: formData,
        isFormData: true,
      });
      setProfile((prev) => (prev ? { ...prev, avatar_url: res.avatar_url } : prev));
      await refreshUser();
      showToast("Avatar Updated", "Your profile photo was uploaded securely.", "success");
    } catch (err) {
      showToast("Upload Failed", err instanceof Error ? err.message : "Invalid file", "error");
    }
  };

  const runBranchComparison = async () => {
    try {
      const res = await apiRequest<{ branches: typeof comparison }>(
        `/api/students/compare-branches?codes=${encodeURIComponent(compareCodes)}`
      );
      setComparison(res.branches);
    } catch (err) {
      showToast("Comparison failed", err instanceof Error ? err.message : "Error", "error");
    }
  };

  return (
    <AppShell>
      {loading ? (
        <LoadingState message="Loading student profile..." />
      ) : (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-4">
              <div className="relative">
                {profile?.avatar_url ? (
                  <img
                    src={buildApiUrl(profile.avatar_url)}
                    alt="Profile avatar"
                    className="w-16 h-16 rounded-2xl object-cover border border-slate-200 dark:border-slate-700"
                  />
                ) : (
                  <div className="w-16 h-16 rounded-2xl bg-brand-600 text-white flex items-center justify-center text-xl font-bold">
                    {fullName.slice(0, 2).toUpperCase()}
                  </div>
                )}
                <label className="absolute -bottom-1 -right-1 p-1.5 rounded-lg bg-white dark:bg-navy-800 border border-slate-200 dark:border-slate-700 cursor-pointer shadow">
                  <Camera className="w-3.5 h-3.5 text-brand-600" />
                  <input type="file" accept="image/png,image/jpeg,image/webp" className="hidden" onChange={handleAvatarUpload} />
                </label>
              </div>
              <div>
                <h1 className="text-2xl font-bold">{fullName}</h1>
                <p className="text-sm text-slate-500">
                  {profile?.branch?.name || branchCode} · Year {currentYear} · Grad {graduationYear}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="text-right">
                <span className="text-xs text-slate-500 block">Profile Completion</span>
                <span className="text-lg font-bold text-brand-600 dark:text-accent-400">
                  {profile?.profile_completion || 0}%
                </span>
              </div>
              <div className="w-28 h-2.5 rounded-full bg-slate-200 dark:bg-navy-800 overflow-hidden">
                <div
                  className="h-full bg-brand-600 rounded-full transition-all"
                  style={{ width: `${profile?.profile_completion || 0}%` }}
                />
              </div>
            </div>
          </div>

          <form onSubmit={handleSave} className="space-y-6">
            <Card>
              <h2 className="font-semibold text-base mb-4">Academic & Contact Information</h2>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-medium mb-1">Full Name</label>
                  <input
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">B.Tech Branch</label>
                  <select
                    value={branchCode}
                    onChange={(e) => setBranchCode(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  >
                    {branches.map((b) => (
                      <option key={b.id} value={b.code}>
                        {b.code} — {b.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">College / University</label>
                  <input
                    value={collegeName}
                    onChange={(e) => setCollegeName(e.target.value)}
                    placeholder="e.g. JNTUH / NIT Warangal"
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Phone (Optional)</label>
                  <input
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="+91 98..."
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Current Year (1-4)</label>
                  <select
                    value={currentYear}
                    onChange={(e) => setCurrentYear(Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  >
                    <option value={1}>1st Year</option>
                    <option value={2}>2nd Year</option>
                    <option value={3}>3rd Year</option>
                    <option value={4}>4th Year</option>
                  </select>
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="block text-xs font-medium mb-1">Grad Year</label>
                    <input
                      type="number"
                      value={graduationYear}
                      onChange={(e) => setGraduationYear(Number(e.target.value))}
                      className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium mb-1">CGPA / %</label>
                    <input
                      type="number"
                      step="0.01"
                      value={cgpa}
                      onChange={(e) => setCgpa(e.target.value)}
                      placeholder="8.4"
                      className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                    />
                  </div>
                </div>
              </div>
            </Card>

            <Card>
              <h2 className="font-semibold text-base mb-4">Technical Skills & Proficiency</h2>
              <div className="flex flex-wrap gap-2 mb-4">
                <select
                  value={newSkillId}
                  onChange={(e) => setNewSkillId(e.target.value)}
                  className="flex-1 min-w-[200px] px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                >
                  {skillsCatalog.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name} ({s.category})
                    </option>
                  ))}
                </select>
                <select
                  value={newSkillLevel}
                  onChange={(e) => setNewSkillLevel(e.target.value as "beginner" | "intermediate" | "advanced")}
                  className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                >
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
                <Button type="button" variant="outline" onClick={handleAddSkill}>
                  <Plus className="w-4 h-4" /> Add Skill
                </Button>
              </div>

              <div className="flex flex-wrap gap-2">
                {selectedSkills.map((sk) => (
                  <div
                    key={sk.skill_id}
                    className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-brand-50 dark:bg-brand-950/50 border border-brand-200 dark:border-brand-800 text-xs"
                  >
                    <span className="font-semibold">{sk.name}</span>
                    <Badge variant="cyan">{sk.proficiency_level}</Badge>
                    <button
                      type="button"
                      onClick={() => setSelectedSkills((prev) => prev.filter((x) => x.skill_id !== sk.skill_id))}
                      className="text-slate-400 hover:text-rose-500"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            </Card>

            <Card>
              <h2 className="font-semibold text-base mb-4">Career Preferences & Portfolio</h2>
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium mb-1">Programming Languages (comma-separated)</label>
                  <input
                    value={languagesText}
                    onChange={(e) => setLanguagesText(e.target.value)}
                    placeholder="Python, Java, SQL"
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Technical Interests (comma-separated)</label>
                  <input
                    value={interestsText}
                    onChange={(e) => setInterestsText(e.target.value)}
                    placeholder="AI/ML, Cloud, Embedded Systems"
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Preferred Job Roles (comma-separated)</label>
                  <input
                    value={rolesText}
                    onChange={(e) => setRolesText(e.target.value)}
                    placeholder="Full Stack Developer, Data Engineer"
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Preferred Locations & Weekly Study Hours</label>
                  <div className="flex gap-2">
                    <input
                      value={locationsText}
                      onChange={(e) => setLocationsText(e.target.value)}
                      placeholder="Hyderabad, Bengaluru"
                      className="flex-1 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                    />
                    <input
                      type="number"
                      min={1}
                      max={80}
                      value={weeklyHours}
                      onChange={(e) => setWeeklyHours(Number(e.target.value))}
                      className="w-24 px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                      title="Weekly study hours"
                    />
                  </div>
                </div>
              </div>

              <div className="mt-4">
                <label className="block text-xs font-medium mb-1">Career Goals</label>
                <textarea
                  rows={2}
                  value={careerGoals}
                  onChange={(e) => setCareerGoals(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                />
              </div>

              <div className="grid sm:grid-cols-3 gap-4 mt-4">
                <div>
                  <label className="block text-xs font-medium mb-1">Certifications (one per line)</label>
                  <textarea
                    rows={3}
                    value={certsText}
                    onChange={(e) => setCertsText(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Projects Built (one per line)</label>
                  <textarea
                    rows={3}
                    value={projectsText}
                    onChange={(e) => setProjectsText(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Internship Experience (one per line)</label>
                  <textarea
                    rows={3}
                    value={internshipsText}
                    onChange={(e) => setInternshipsText(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                  />
                </div>
              </div>

              <div className="mt-5 flex justify-end">
                <Button type="submit" loading={saving}>
                  <Save className="w-4 h-4" /> Save Profile
                </Button>
              </div>
            </Card>
          </form>

          {/* Branch Comparison Tool */}
          <Card>
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
              <div>
                <h2 className="font-semibold text-base flex items-center gap-2">
                  <GitCompare className="w-5 h-5 text-brand-600" /> B.Tech Branch Comparison Tool
                </h2>
                <p className="text-xs text-slate-500">Compare career roles and entry salary estimates across branches.</p>
              </div>
              <div className="flex gap-2">
                <input
                  value={compareCodes}
                  onChange={(e) => setCompareCodes(e.target.value)}
                  placeholder="CSE,ECE,MECH"
                  className="px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs"
                />
                <Button type="button" size="sm" variant="outline" onClick={runBranchComparison}>
                  Compare Branches
                </Button>
              </div>
            </div>
            {comparison.length > 0 && (
              <div className="grid md:grid-cols-3 gap-4">
                {comparison.map((b) => (
                  <div key={b.code} className="p-4 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-navy-950/60">
                    <div className="flex items-center justify-between">
                      <Badge variant="blue">{b.code}</Badge>
                      <span className="text-xs text-slate-500">{b.career_count} roles</span>
                    </div>
                    <h3 className="font-semibold text-sm mt-2">{b.name}</h3>
                    <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
                      Est. Entry Band: ₹{b.avg_entry_min_lpa}–{b.avg_entry_max_lpa} LPA
                    </p>
                    <ul className="mt-2 space-y-1 text-xs text-slate-600 dark:text-slate-300">
                      {b.top_roles.map((r) => (
                        <li key={r}>• {r}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </div>
      )}
    </AppShell>
  );
};
