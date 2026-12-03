import React, { useEffect, useState } from "react";
import { BellRing, ShieldAlert, ShieldCheck, Users } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiRequest } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface AnalyticsData {
  totals: Record<string, number>;
  ai_monitoring: {
    mean_recommendation_match_score: number;
    mean_user_feedback_rating: number;
    feedback_count: number;
  };
  students_by_branch: Array<{ branch: string; students: number }>;
}

interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  role: "student" | "mentor" | "admin";
  is_active: boolean;
}

interface AuditItem {
  id: string;
  actor_email?: string;
  action: string;
  resource_type: string;
  created_at: string;
}

export const AdminDashboardPage: React.FC = () => {
  const { showToast } = useToast();
  const [tab, setTab] = useState<"analytics" | "users" | "content" | "audit">("analytics");
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditItem[]>([]);
  const [loading, setLoading] = useState(true);

  // Content Creation Forms
  const [branchCode, setBranchCode] = useState("");
  const [branchName, setBranchName] = useState("");
  const [branchFocus, setBranchFocus] = useState("");

  const [careerTitle, setCareerTitle] = useState("");
  const [careerSlug, setCareerSlug] = useState("");
  const [careerSummary, setCareerSummary] = useState("");

  const [notifTitle, setNotifTitle] = useState("");
  const [notifMsg, setNotifMsg] = useState("");

  const loadAdmin = async () => {
    setLoading(true);
    try {
      const [an, us, al] = await Promise.all([
        apiRequest<AnalyticsData>("/api/admin/analytics"),
        apiRequest<AdminUser[]>("/api/admin/users"),
        apiRequest<AuditItem[]>("/api/admin/audit-logs"),
      ]);
      setAnalytics(an);
      setUsers(us);
      setAuditLogs(al);
    } catch (err) {
      showToast("Admin Error", err instanceof Error ? err.message : "Failed to load", "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAdmin();
  }, []);

  const updateUserRole = async (id: string, role: string, is_active: boolean) => {
    await apiRequest(`/api/admin/users/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ role, is_active }),
    });
    showToast("User Updated", "Role/status saved.", "success");
    await loadAdmin();
  };

  const addBranch = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiRequest("/api/admin/branches", {
        method: "POST",
        body: JSON.stringify({
          code: branchCode,
          name: branchName,
          short_name: branchCode,
          description: branchFocus,
          core_focus: branchFocus,
        }),
      });
      setBranchCode("");
      setBranchName("");
      setBranchFocus("");
      showToast("Branch Added", "New engineering branch created.", "success");
      await loadAdmin();
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const addCareer = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiRequest("/api/admin/careers", {
        method: "POST",
        body: JSON.stringify({
          title: careerTitle,
          slug: careerSlug,
          summary: careerSummary,
        }),
      });
      setCareerTitle("");
      setCareerSlug("");
      setCareerSummary("");
      showToast("Career Added", "New career role added to catalog.", "success");
      await loadAdmin();
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const sendBroadcast = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest<{ sent_count: number }>("/api/admin/notifications", {
      method: "POST",
      body: JSON.stringify({ title: notifTitle, message: notifMsg }),
    });
    setNotifTitle("");
    setNotifMsg("");
    showToast("Notification Sent", `Delivered to ${res.sent_count} active users.`, "success");
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <ShieldCheck className="w-6 h-6 text-brand-600" /> Admin Management & Analytics Console
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Manage users, engineering branches, career roles, AI monitoring, notifications, and audit trails.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {(["analytics", "users", "content", "audit"] as const).map((t) => (
              <Button key={t} size="sm" variant={tab === t ? "primary" : "outline"} onClick={() => setTab(t)}>
                {t.toUpperCase()}
              </Button>
            ))}
          </div>
        </div>

        {loading || !analytics ? (
          <LoadingState message="Loading admin telemetry..." />
        ) : tab === "analytics" ? (
          <div className="space-y-6">
            <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-6 gap-4">
              {Object.entries(analytics.totals).slice(0, 12).map(([k, v]) => (
                <Card key={k} className="p-4">
                  <span className="text-[11px] uppercase text-slate-500 block">{k.replace(/_/g, " ")}</span>
                  <span className="text-2xl font-bold mt-1 block">{v}</span>
                </Card>
              ))}
            </div>

            <div className="grid lg:grid-cols-2 gap-6">
              <Card>
                <h2 className="font-semibold mb-3">Registered Students by Branch</h2>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={analytics.students_by_branch}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                      <XAxis dataKey="branch" />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="students" fill="#2563EB" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Card>
              <Card className="space-y-4">
                <h2 className="font-semibold">AI Recommendation Performance Monitoring</h2>
                <div className="grid grid-cols-3 gap-3">
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-center">
                    <span className="text-xs text-slate-500 block">Mean Match</span>
                    <span className="text-xl font-bold">{analytics.ai_monitoring.mean_recommendation_match_score}%</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-center">
                    <span className="text-xs text-slate-500 block">User Rating</span>
                    <span className="text-xl font-bold">{analytics.ai_monitoring.mean_user_feedback_rating}/5</span>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-center">
                    <span className="text-xs text-slate-500 block">Feedback Count</span>
                    <span className="text-xl font-bold">{analytics.ai_monitoring.feedback_count}</span>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        ) : tab === "users" ? (
          <Card className="overflow-x-auto">
            <h2 className="font-semibold flex items-center gap-2 mb-4">
              <Users className="w-5 h-5 text-brand-600" /> Registered Users ({users.length})
            </h2>
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <tr>
                  <th className="py-2 pr-4">Name</th>
                  <th className="py-2 pr-4">Email</th>
                  <th className="py-2 pr-4">Role</th>
                  <th className="py-2 pr-4">Status</th>
                  <th className="py-2 pr-4">Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id} className="border-b border-slate-100 dark:border-slate-800/60">
                    <td className="py-2.5 pr-4 font-medium">{u.full_name}</td>
                    <td className="py-2.5 pr-4 text-xs">{u.email}</td>
                    <td className="py-2.5 pr-4"><Badge variant="blue">{u.role}</Badge></td>
                    <td className="py-2.5 pr-4">
                      <Badge variant={u.is_active ? "green" : "rose"}>{u.is_active ? "Active" : "Disabled"}</Badge>
                    </td>
                    <td className="py-2.5 pr-4 flex gap-2">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => updateUserRole(u.id, u.role === "student" ? "mentor" : "student", u.is_active)}
                      >
                        Toggle Student/Mentor
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => updateUserRole(u.id, u.role, !u.is_active)}
                      >
                        {u.is_active ? "Disable" : "Enable"}
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
        ) : tab === "content" ? (
          <div className="grid md:grid-cols-3 gap-6">
            <Card>
              <h2 className="font-semibold mb-3">Add Engineering Branch</h2>
              <form onSubmit={addBranch} className="space-y-3">
                <input required value={branchCode} onChange={(e) => setBranchCode(e.target.value)} placeholder="Code (e.g. AERO)" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <input required value={branchName} onChange={(e) => setBranchName(e.target.value)} placeholder="Full Name" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <input required value={branchFocus} onChange={(e) => setBranchFocus(e.target.value)} placeholder="Core Focus" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <Button type="submit" className="w-full">Add Branch</Button>
              </form>
            </Card>
            <Card>
              <h2 className="font-semibold mb-3">Add Career Role</h2>
              <form onSubmit={addCareer} className="space-y-3">
                <input required value={careerTitle} onChange={(e) => setCareerTitle(e.target.value)} placeholder="Career Title" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <input required value={careerSlug} onChange={(e) => setCareerSlug(e.target.value)} placeholder="url-slug" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <textarea required rows={3} value={careerSummary} onChange={(e) => setCareerSummary(e.target.value)} placeholder="Role summary..." className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <Button type="submit" className="w-full">Add Career</Button>
              </form>
            </Card>
            <Card>
              <h2 className="font-semibold mb-3 flex items-center gap-2"><BellRing className="w-4 h-4 text-brand-600" /> Broadcast Notification</h2>
              <form onSubmit={sendBroadcast} className="space-y-3">
                <input required value={notifTitle} onChange={(e) => setNotifTitle(e.target.value)} placeholder="Announcement Title" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <textarea required rows={3} value={notifMsg} onChange={(e) => setNotifMsg(e.target.value)} placeholder="Message to all students..." className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                <Button type="submit" className="w-full">Send Broadcast</Button>
              </form>
            </Card>
          </div>
        ) : (
          <Card className="overflow-x-auto">
            <h2 className="font-semibold flex items-center gap-2 mb-4">
              <ShieldAlert className="w-5 h-5 text-brand-600" /> Security & Admin Audit Logs
            </h2>
            <table className="w-full text-xs text-left">
              <thead className="uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <tr>
                  <th className="py-2 pr-4">Action</th>
                  <th className="py-2 pr-4">Actor</th>
                  <th className="py-2 pr-4">Resource</th>
                  <th className="py-2 pr-4">Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {auditLogs.map((l) => (
                  <tr key={l.id} className="border-b border-slate-100 dark:border-slate-800/60">
                    <td className="py-2 pr-4 font-semibold">{l.action}</td>
                    <td className="py-2 pr-4">{l.actor_email || "system"}</td>
                    <td className="py-2 pr-4">{l.resource_type}</td>
                    <td className="py-2 pr-4 text-slate-400">{l.created_at}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Card>
        )}
      </div>
    </AppShell>
  );
};
