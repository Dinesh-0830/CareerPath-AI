import React, { useEffect, useState } from "react";
import { Code2, Github, Play, Terminal } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiRequest } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface ChallengeItem {
  id: string;
  title: string;
  language: string;
  topic: string;
  difficulty: string;
  problem_statement: string;
  starter_code: string;
  sample_input: string;
  sample_output: string;
  hints: string[];
  is_solved: boolean;
}

interface GitHubReport {
  github_username: string;
  profile_data: { name?: string; bio?: string; public_repos?: number; followers?: number; html_url?: string };
  repo_count: number;
  languages_breakdown: Record<string, number>;
  readme_quality_score: number;
  portfolio_completeness_score: number;
  diversity_score: number;
  career_relevance: string[];
  suggestions: string[];
  top_repositories: Array<{ name: string; description?: string; language?: string; stars: number; html_url: string }>;
  source_status: string;
}

export const CodingArenaPage: React.FC = () => {
  const { showToast } = useToast();
  const [tab, setTab] = useState<"coding" | "github">("coding");

  const [challenges, setChallenges] = useState<ChallengeItem[]>([]);
  const [language, setLanguage] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const [selected, setSelected] = useState<ChallengeItem | null>(null);
  const [code, setCode] = useState("");
  const [runResult, setRunResult] = useState<{
    status: string;
    passed_tests: number;
    total_tests: number;
    execution_output: string;
    execution_mode: string;
  } | null>(null);
  const [analytics, setAnalytics] = useState<{
    total_challenges: number;
    solved_count: number;
    total_submissions: number;
    by_language: Array<{ language: string; attempts: number; passed: number }>;
  } | null>(null);
  const [running, setRunning] = useState(false);
  const [loading, setLoading] = useState(true);

  const [ghUser, setGhUser] = useState("");
  const [ghLoading, setGhLoading] = useState(false);
  const [ghReport, setGhReport] = useState<GitHubReport | null>(null);

  const loadArena = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (language) params.set("language", language);
      if (difficulty) params.set("difficulty", difficulty);
      const [ch, an] = await Promise.all([
        apiRequest<ChallengeItem[]>(`/api/arena/coding/challenges?${params.toString()}`),
        apiRequest<typeof analytics>("/api/arena/coding/analytics").catch(() => null),
      ]);
      setChallenges(ch);
      if (ch.length > 0) {
        setSelected(ch[0]);
        setCode(ch[0].starter_code);
      }
      setAnalytics(an);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadArena();
  }, [language, difficulty]);

  const submitCode = async () => {
    if (!selected) return;
    setRunning(true);
    try {
      const res = await apiRequest<typeof runResult>(`/api/arena/coding/challenges/${selected.id}/submit`, {
        method: "POST",
        body: JSON.stringify({ code }),
      });
      setRunResult(res);
      showToast("Executed in Sandbox", `${res?.passed_tests}/${res?.total_tests} test cases passed`, res?.status === "passed" ? "success" : "info");
      const an = await apiRequest<typeof analytics>("/api/arena/coding/analytics").catch(() => null);
      if (an) setAnalytics(an);
    } catch (err) {
      showToast("Execution Failed", err instanceof Error ? err.message : "Error", "error");
    } finally {
      setRunning(false);
    }
  };

  const analyzeGitHub = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ghUser.trim()) return;
    setGhLoading(true);
    try {
      const res = await apiRequest<GitHubReport>("/api/arena/github/analyze", {
        method: "POST",
        body: JSON.stringify({ username: ghUser.trim() }),
      });
      setGhReport(res);
      showToast("GitHub Analyzed", `Portfolio completeness: ${res.portfolio_completeness_score}%`, "success");
    } catch (err) {
      showToast("GitHub API Notice", err instanceof Error ? err.message : "Could not fetch profile", "error");
    } finally {
      setGhLoading(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <Code2 className="w-6 h-6 text-brand-600" /> Coding Practice Arena & GitHub Analyzer
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Sandboxed coding challenges (Python, SQL, Java, C, C++, DSA) and live GitHub portfolio analysis.
            </p>
          </div>
          <div className="flex gap-2">
            <Button size="sm" variant={tab === "coding" ? "primary" : "outline"} onClick={() => setTab("coding")}>
              <Terminal className="w-4 h-4" /> Coding Arena
            </Button>
            <Button size="sm" variant={tab === "github" ? "primary" : "outline"} onClick={() => setTab("github")}>
              <Github className="w-4 h-4" /> GitHub Analyzer
            </Button>
          </div>
        </div>

        {tab === "coding" ? (
          loading ? (
            <LoadingState message="Loading coding challenges..." />
          ) : (
            <div className="space-y-5">
              <Card className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex flex-wrap gap-2">
                  <select value={language} onChange={(e) => setLanguage(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                    <option value="">All Languages</option>
                    <option value="python">Python</option>
                    <option value="sql">SQL</option>
                    <option value="java">Java</option>
                    <option value="c">C</option>
                    <option value="cpp">C++</option>
                  </select>
                  <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                    <option value="">All Difficulty</option>
                    <option value="beginner">Beginner</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                  </select>
                </div>
                {analytics && (
                  <div className="flex gap-2 text-xs">
                    <Badge variant="green">Solved: {analytics.solved_count}/{analytics.total_challenges}</Badge>
                    <Badge variant="blue">Submissions: {analytics.total_submissions}</Badge>
                  </div>
                )}
              </Card>

              <div className="grid lg:grid-cols-3 gap-6">
                <div className="space-y-2.5 max-h-[540px] overflow-y-auto pr-1">
                  {challenges.map((c) => (
                    <button
                      key={c.id}
                      onClick={() => { setSelected(c); setCode(c.starter_code); setRunResult(null); }}
                      className={`w-full text-left p-3.5 rounded-2xl border ${
                        selected?.id === c.id ? "border-brand-600 bg-brand-50 dark:bg-brand-950/40" : "border-slate-200 dark:border-slate-800 bg-white dark:bg-navy-900"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-1 mb-1">
                        <Badge variant="blue">{c.language.toUpperCase()}</Badge>
                        <Badge variant={c.is_solved ? "green" : "slate"}>{c.is_solved ? "Solved" : c.difficulty}</Badge>
                      </div>
                      <p className="font-semibold text-sm">{c.title}</p>
                      <p className="text-[11px] text-slate-400 mt-0.5">{c.topic}</p>
                    </button>
                  ))}
                </div>

                <div className="lg:col-span-2 space-y-4">
                  {selected && (
                    <Card className="space-y-4">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <Badge variant="cyan">{selected.language.toUpperCase()}</Badge>
                          <Badge variant="slate">{selected.topic}</Badge>
                        </div>
                        <h2 className="text-lg font-bold">{selected.title}</h2>
                        <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">{selected.problem_statement}</p>
                        <div className="mt-2 p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-xs">
                          <p><strong>Sample Input:</strong> {selected.sample_input}</p>
                          <p><strong>Expected Output:</strong> {selected.sample_output}</p>
                        </div>
                      </div>

                      <textarea
                        rows={10}
                        value={code}
                        onChange={(e) => setCode(e.target.value)}
                        className="w-full p-3.5 rounded-xl font-mono text-xs border border-slate-300 dark:border-slate-700 bg-slate-950 text-emerald-300"
                      />

                      <div className="flex items-center justify-between">
                        <span className="text-xs text-slate-500">Hint: {selected.hints[0]}</span>
                        <Button onClick={submitCode} loading={running}>
                          <Play className="w-4 h-4" /> Run in Sandbox
                        </Button>
                      </div>

                      {runResult && (
                        <div className={`p-3.5 rounded-xl border text-xs ${runResult.status === "passed" ? "bg-emerald-50 dark:bg-emerald-950/30 border-emerald-200 dark:border-emerald-900" : "bg-amber-50 dark:bg-amber-950/30 border-amber-200 dark:border-amber-900"}`}>
                          <div className="flex items-center justify-between mb-1">
                            <strong className="uppercase">{runResult.status} ({runResult.passed_tests}/{runResult.total_tests} tests)</strong>
                            <Badge variant="slate">{runResult.execution_mode}</Badge>
                          </div>
                          <pre className="whitespace-pre-wrap font-mono text-[11px]">{runResult.execution_output}</pre>
                        </div>
                      )}
                    </Card>
                  )}
                </div>
              </div>
            </div>
          )
        ) : (
          <div className="space-y-6">
            <Card>
              <form onSubmit={analyzeGitHub} className="flex flex-wrap gap-3 items-center">
                <input
                  required
                  value={ghUser}
                  onChange={(e) => setGhUser(e.target.value)}
                  placeholder="Enter public GitHub username (e.g. torvalds, tiangolo)"
                  className="flex-1 min-w-[240px] px-4 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                />
                <Button type="submit" loading={ghLoading}>
                  <Github className="w-4 h-4" /> Analyze Public Profile
                </Button>
              </form>
            </Card>

            {ghReport && (
              <div className="space-y-5">
                <div className="grid sm:grid-cols-4 gap-4">
                  <Card><span className="text-xs text-slate-500">Public Repos</span><p className="text-2xl font-bold mt-1">{ghReport.repo_count}</p></Card>
                  <Card><span className="text-xs text-slate-500">Portfolio Completeness</span><p className="text-2xl font-bold text-brand-600 mt-1">{ghReport.portfolio_completeness_score}%</p></Card>
                  <Card><span className="text-xs text-slate-500">README Quality</span><p className="text-2xl font-bold text-cyan-600 mt-1">{ghReport.readme_quality_score}%</p></Card>
                  <Card><span className="text-xs text-slate-500">Stack Diversity</span><p className="text-2xl font-bold text-emerald-600 mt-1">{ghReport.diversity_score}%</p></Card>
                </div>

                <div className="grid lg:grid-cols-2 gap-6">
                  <Card>
                    <h2 className="font-semibold mb-3">Language Distribution ({ghReport.source_status})</h2>
                    <div className="h-64 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={Object.entries(ghReport.languages_breakdown).map(([lang, count]) => ({ lang, count }))}>
                          <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                          <XAxis dataKey="lang" />
                          <YAxis allowDecimals={false} />
                          <Tooltip />
                          <Bar dataKey="count" fill="#2563EB" radius={[4, 4, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </Card>

                  <Card className="space-y-3 text-xs">
                    <h2 className="font-semibold text-base">Career Relevance & Recommendations</h2>
                    <div>
                      <p className="font-semibold text-slate-600 dark:text-slate-300 mb-1">Career Signals:</p>
                      <ul className="list-disc pl-5 space-y-1">{ghReport.career_relevance.map((c) => <li key={c}>{c}</li>)}</ul>
                    </div>
                    <div>
                      <p className="font-semibold text-slate-600 dark:text-slate-300 mb-1">Portfolio Improvements:</p>
                      <ul className="list-disc pl-5 space-y-1 text-amber-700 dark:text-amber-300">{ghReport.suggestions.map((s) => <li key={s}>{s}</li>)}</ul>
                    </div>
                  </Card>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
};
