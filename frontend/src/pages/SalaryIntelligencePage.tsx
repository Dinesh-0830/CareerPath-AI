import React, { useEffect, useState } from "react";
import { IndianRupee, Info } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiRequest } from "@/services/api";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Card, LoadingState } from "@/components/ui/Common";

interface SalaryItem {
  id: string;
  career_role: string;
  branch_code: string;
  company_name?: string;
  experience_band: string;
  location: string;
  region_scope: string;
  currency: string;
  salary_period: string;
  min_amount: number;
  median_amount: number;
  max_amount: number;
  is_estimate: boolean;
  provenance: { source_name: string; last_verified_date?: string; data_status: string; licensing_notes?: string };
}

export const SalaryIntelligencePage: React.FC = () => {
  const [records, setRecords] = useState<SalaryItem[]>([]);
  const [scope, setScope] = useState<"domestic" | "international">("domestic");
  const [branch, setBranch] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams({ region_scope: scope });
    if (branch) params.set("branch", branch);
    apiRequest<SalaryItem[]>(`/api/salaries?${params.toString()}`)
      .then(setRecords)
      .finally(() => setLoading(false));
  }, [scope, branch]);

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <IndianRupee className="w-6 h-6 text-brand-600" /> Salary Intelligence
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Explore estimated salary bands across engineering branches, roles, and domestic/international markets.
            </p>
          </div>
          <div className="flex gap-2">
            <select
              value={scope}
              onChange={(e) => setScope(e.target.value as "domestic" | "international")}
              className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 text-sm"
            >
              <option value="domestic">Domestic (India INR LPA)</option>
              <option value="international">International (USD / EUR)</option>
            </select>
            <select
              value={branch}
              onChange={(e) => setBranch(e.target.value)}
              className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-900 text-sm"
            >
              <option value="">All Branches</option>
              {["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL", "CHEM", "BIOTECH"].map((b) => (
                <option key={b} value={b}>{b}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="p-3.5 rounded-2xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 text-xs flex items-start gap-2">
          <Info className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
          <span>
            <strong>Transparency Notice:</strong> Figures shown below are curated market estimates and sample ranges for career planning — not guaranteed compensation.
          </span>
        </div>

        {loading ? (
          <LoadingState message="Loading salary intelligence..." />
        ) : (
          <>
            <Card>
              <h2 className="font-semibold mb-4">
                Salary Range Comparison ({scope === "domestic" ? "INR LPA" : "Annual Local Currency"})
              </h2>
              <div className="h-80 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={records.slice(0, 10)}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                    <XAxis dataKey="career_role" tick={{ fontSize: 10 }} interval={0} angle={-15} textAnchor="end" height={60} />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="min_amount" name="Min" fill="#94A3B8" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="median_amount" name="Median" fill="#2563EB" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="max_amount" name="Max" fill="#06B6D4" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                  <tr>
                    <th className="py-2.5 pr-4">Role</th>
                    <th className="py-2.5 pr-4">Branch</th>
                    <th className="py-2.5 pr-4">Experience</th>
                    <th className="py-2.5 pr-4">Location</th>
                    <th className="py-2.5 pr-4">Range (Min / Med / Max)</th>
                    <th className="py-2.5 pr-4">Status & Verified</th>
                  </tr>
                </thead>
                <tbody>
                  {records.map((r) => (
                    <tr key={r.id} className="border-b border-slate-100 dark:border-slate-800/60">
                      <td className="py-3 pr-4 font-semibold">{r.career_role}</td>
                      <td className="py-3 pr-4"><Badge variant="blue">{r.branch_code}</Badge></td>
                      <td className="py-3 pr-4 text-xs">{r.experience_band}</td>
                      <td className="py-3 pr-4 text-xs">{r.location}</td>
                      <td className="py-3 pr-4 font-medium text-emerald-600 dark:text-emerald-400">
                        {r.currency === "INR"
                          ? `₹${r.min_amount} / ₹${r.median_amount} / ₹${r.max_amount} LPA`
                          : `${r.currency} ${r.min_amount.toLocaleString()} / ${r.median_amount.toLocaleString()} / ${r.max_amount.toLocaleString()}`}
                      </td>
                      <td className="py-3 pr-4 text-xs">
                        <Badge variant="amber">{r.provenance.data_status}</Badge>
                        <span className="text-slate-400 ml-2">{r.provenance.last_verified_date}</span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Card>
          </>
        )}
      </div>
    </AppShell>
  );
};
