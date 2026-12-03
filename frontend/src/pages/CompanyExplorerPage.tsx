import React, { useEffect, useState } from "react";
import { Building2, ExternalLink, MapPin, Search } from "lucide-react";
import { apiRequest } from "@/services/api";
import type { Branch } from "@/types";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, EmptyState, LoadingState, Modal } from "@/components/ui/Common";

interface CompanyItem {
  id: string;
  name: string;
  slug: string;
  industry: string;
  overview: string;
  website_url: string;
  careers_url: string;
  locations: string[];
  suitable_branches: string[];
  hiring_roles: string[];
  required_skills: string[];
  eligibility_criteria: string;
  experience_requirements: string;
  internship_opportunities: string;
  hiring_process: string[];
  interview_prep_resources: string[];
  provenance: { data_status: string; last_verified_date?: string; source_name: string };
}

export const CompanyExplorerPage: React.FC = () => {
  const [companies, setCompanies] = useState<CompanyItem[]>([]);
  const [branches, setBranches] = useState<Branch[]>([]);
  const [branch, setBranch] = useState("");
  const [industry, setIndustry] = useState("");
  const [location, setLocation] = useState("");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [activeCompany, setActiveCompany] = useState<CompanyItem | null>(null);

  const loadCompanies = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (branch) params.set("branch", branch);
      if (industry) params.set("industry", industry);
      if (location) params.set("location", location);
      if (search.trim()) params.set("search", search.trim());
      const [cData, bData] = await Promise.all([
        apiRequest<CompanyItem[]>(`/api/companies?${params.toString()}`),
        apiRequest<Branch[]>("/api/branches"),
      ]);
      setCompanies(cData);
      setBranches(bData);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadCompanies();
  }, [branch, industry]);

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Building2 className="w-6 h-6 text-brand-600" /> Company Explorer
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Explore recruiters across Software, Semiconductors, EV, Automotive, Infrastructure, and Biotech.
          </p>
        </div>

        <Card className="flex flex-wrap gap-3 items-center">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && loadCompanies()}
              placeholder="Search company or role..."
              className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
            />
          </div>
          <select
            value={branch}
            onChange={(e) => setBranch(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">All Branches</option>
            {branches.map((b) => <option key={b.id} value={b.code}>{b.code}</option>)}
          </select>
          <select
            value={industry}
            onChange={(e) => setIndustry(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          >
            <option value="">All Industries</option>
            <option value="Software">Software & Product</option>
            <option value="Semiconductors">Semiconductors</option>
            <option value="Automotive">Automotive & EV</option>
            <option value="Infrastructure">Infrastructure & EPC</option>
            <option value="IT Services">IT Services</option>
            <option value="Biotechnology">Biotechnology</option>
          </select>
          <input
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="Location (e.g. Hyderabad)"
            className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
          />
          <Button size="sm" onClick={loadCompanies}>Apply</Button>
        </Card>

        {loading ? (
          <LoadingState message="Loading companies..." />
        ) : companies.length === 0 ? (
          <EmptyState title="No companies match your filters" description="Try broadening branch or industry filters." />
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
            {companies.map((c) => (
              <Card key={c.id} className="flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <Badge variant="blue">{c.industry}</Badge>
                    <Badge variant={c.provenance.data_status === "verified_official" ? "green" : "amber"}>
                      {c.provenance.data_status}
                    </Badge>
                  </div>
                  <h3 className="text-lg font-bold mt-3">{c.name}</h3>
                  <p className="text-xs text-slate-600 dark:text-slate-400 mt-1 line-clamp-2">{c.overview}</p>
                  <div className="flex items-center gap-1 text-xs text-slate-500 mt-2">
                    <MapPin className="w-3.5 h-3.5" />
                    <span className="truncate">{c.locations.join(", ")}</span>
                  </div>
                  <div className="flex flex-wrap gap-1 mt-3">
                    {c.suitable_branches.map((b) => (
                      <span key={b} className="px-2 py-0.5 rounded bg-slate-100 dark:bg-navy-800 text-[11px] font-medium">
                        {b}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="mt-4 pt-3 border-t border-slate-100 dark:border-slate-800 flex gap-2">
                  <Button size="sm" className="flex-1" onClick={() => setActiveCompany(c)}>
                    Hiring Details
                  </Button>
                  <a href={c.careers_url} target="_blank" rel="noreferrer">
                    <Button size="sm" variant="outline">
                      Careers <ExternalLink className="w-3.5 h-3.5" />
                    </Button>
                  </a>
                </div>
              </Card>
            ))}
          </div>
        )}

        <Modal open={Boolean(activeCompany)} title={activeCompany?.name || ""} onClose={() => setActiveCompany(null)}>
          {activeCompany && (
            <div className="space-y-3 text-sm">
              <p className="text-slate-600 dark:text-slate-300">{activeCompany.overview}</p>
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200 dark:border-slate-800 text-xs space-y-1">
                <p><strong>Eligibility:</strong> {activeCompany.eligibility_criteria}</p>
                <p><strong>Experience:</strong> {activeCompany.experience_requirements}</p>
                <p><strong>Internships:</strong> {activeCompany.internship_opportunities}</p>
              </div>
              <div>
                <h4 className="font-semibold text-xs uppercase text-slate-500 mb-1">Hiring Roles</h4>
                <div className="flex flex-wrap gap-1.5">
                  {activeCompany.hiring_roles.map((r) => <Badge key={r} variant="cyan">{r}</Badge>)}
                </div>
              </div>
              <div>
                <h4 className="font-semibold text-xs uppercase text-slate-500 mb-1">Typical Hiring Process</h4>
                <ol className="list-decimal pl-5 text-xs space-y-1">
                  {activeCompany.hiring_process.map((step) => <li key={step}>{step}</li>)}
                </ol>
              </div>
              <div className="text-xs text-slate-500">
                <strong>Prep Note:</strong> {activeCompany.interview_prep_resources.join(" ")}
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <a href={activeCompany.website_url} target="_blank" rel="noreferrer">
                  <Button size="sm" variant="outline">Official Site</Button>
                </a>
                <a href={activeCompany.careers_url} target="_blank" rel="noreferrer">
                  <Button size="sm">Official Careers Page</Button>
                </a>
              </div>
            </div>
          )}
        </Modal>
      </div>
    </AppShell>
  );
};
