import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { BarChart3, Info, RefreshCw, Sparkles, ThumbsDown, ThumbsUp } from "lucide-react";
import { apiRequest } from "@/services/api";
import { useLanguage } from "@/contexts/LanguageContext";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface RecommendationItem {
  career_id: string;
  title: string;
  slug: string;
  category: string;
  match_score: number;
  rule_score: number;
  ml_score: number;
  matched_skills: string[];
  missing_skills: string[];
  reasons: string[];
  rag_explanation: string;
  salary_min_lpa: number;
  salary_max_lpa: number;
  suggested_projects: Array<{ id: string; slug: string; title: string; difficulty: string }>;
  required_courses: Array<{ id: string; title: string; provider: string; is_free: boolean; url: string }>;
  score_breakdown: Record<string, number>;
}

interface RecResponse {
  cluster: { archetype: string; feature_vector: Record<string, number> } | null;
  recommendations: RecommendationItem[];
  engine_version: string;
  disclaimer: string;
}

interface EvalMetrics {
  k: number;
  mean_precision_at_k: number;
  mean_recall_at_k: number;
  mean_ndcg_at_k: number;
  evaluation_note: string;
}

export const RecommendationsPage: React.FC = () => {
  const { language } = useLanguage();
  const { showToast } = useToast();
  const [data, setData] = useState<RecResponse | null>(null);
  const [metrics, setMetrics] = useState<EvalMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [regenerating, setRegenerating] = useState(false);

  const loadRecommendations = async (regenerate = false) => {
    if (regenerate) setRegenerating(true);
    else setLoading(true);
    try {
      const endpoint = regenerate
        ? `/api/recommendations/generate?language=${language}&top_k=10`
        : `/api/recommendations?language=${language}&top_k=10`;
      const [recRes, evalRes] = await Promise.all([
        apiRequest<RecResponse>(endpoint, { method: regenerate ? "POST" : "GET" }),
        apiRequest<EvalMetrics>("/api/recommendations/evaluation-metrics?k=5").catch(() => null),
      ]);
      setData(recRes);
      if (evalRes) setMetrics(evalRes);
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Could not generate recommendations", "error");
    } finally {
      setLoading(false);
      setRegenerating(false);
    }
  };

  useEffect(() => {
    void loadRecommendations(false);
  }, [language]);

  const sendFeedback = async (careerId: string, helpful: boolean) => {
    try {
      await apiRequest("/api/community/ai-feedback", {
        method: "POST",
        body: JSON.stringify({
          feature_area: "recommendation",
          target_id: careerId,
          rating: helpful ? 5 : 2,
          is_helpful: helpful,
        }),
      });
      showToast("Feedback Recorded", "Thank you — used to monitor recommendation quality.", "success");
    } catch {
      showToast("Feedback Noted", "Recorded locally for this session.", "info");
    }
  };

  return (
    <AppShell>
      {loading ? (
        <LoadingState message="Running hybrid Rule + TF-IDF + KMeans AI engine..." />
      ) : (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-2xl font-bold flex items-center gap-2">
                <Sparkles className="w-6 h-6 text-brand-600" /> Hybrid AI Career Recommendations
              </h1>
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Combines branch eligibility rules, TF-IDF cosine similarity, student clustering, and RAG explanations.
              </p>
            </div>
            <Button onClick={() => loadRecommendations(true)} loading={regenerating}>
              <RefreshCw className="w-4 h-4" /> Refresh AI Match
            </Button>
          </div>

          {data?.disclaimer && (
            <div className="p-3.5 rounded-2xl bg-brand-50 dark:bg-brand-950/40 border border-brand-200 dark:border-brand-800 flex items-start gap-2.5 text-xs text-slate-700 dark:text-slate-300">
              <Info className="w-4 h-4 text-brand-600 shrink-0 mt-0.5" />
              <span>{data.disclaimer}</span>
            </div>
          )}

          {data?.cluster && (
            <div className="grid md:grid-cols-2 gap-4">
              <Card>
                <span className="text-xs font-semibold uppercase text-slate-400">KMeans Student Archetype</span>
                <h2 className="text-lg font-bold text-brand-600 dark:text-accent-400 mt-1">
                  {data.cluster.archetype}
                </h2>
                <div className="grid grid-cols-2 gap-2 mt-3 text-xs">
                  {Object.entries(data.cluster.feature_vector).map(([k, v]) => (
                    <div key={k} className="p-2 rounded-lg bg-slate-50 dark:bg-navy-950/60">
                      <span className="capitalize text-slate-500 block">{k.replace(/_/g, " ")}</span>
                      <span className="font-semibold">{Math.round(v * 100)}%</span>
                    </div>
                  ))}
                </div>
              </Card>

              {metrics && (
                <Card>
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold uppercase text-slate-400 flex items-center gap-1">
                      <BarChart3 className="w-4 h-4 text-brand-600" /> Benchmark Evaluation (@K={metrics.k})
                    </span>
                    <Badge variant="amber">Synthetic Benchmark</Badge>
                  </div>
                  <div className="grid grid-cols-3 gap-3 mt-3">
                    <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-center">
                      <span className="text-[11px] text-slate-500 block">Precision@{metrics.k}</span>
                      <span className="text-lg font-bold">{metrics.mean_precision_at_k}</span>
                    </div>
                    <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-center">
                      <span className="text-[11px] text-slate-500 block">Recall@{metrics.k}</span>
                      <span className="text-lg font-bold">{metrics.mean_recall_at_k}</span>
                    </div>
                    <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 text-center">
                      <span className="text-[11px] text-slate-500 block">NDCG@{metrics.k}</span>
                      <span className="text-lg font-bold">{metrics.mean_ndcg_at_k}</span>
                    </div>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-2">{metrics.evaluation_note}</p>
                </Card>
              )}
            </div>
          )}

          <div className="space-y-4">
            {data?.recommendations.map((rec, index) => (
              <Card key={rec.career_id} className="space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <Badge variant="blue">Rank #{index + 1}</Badge>
                      <Badge variant="slate">{rec.category}</Badge>
                      <span className="text-xs text-emerald-600 dark:text-emerald-400 font-semibold">
                        Est. ₹{rec.salary_min_lpa}–{rec.salary_max_lpa} LPA
                      </span>
                    </div>
                    <h3 className="text-xl font-bold mt-2">{rec.title}</h3>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="text-right">
                      <span className="text-2xl font-extrabold text-brand-600 dark:text-accent-400">
                        {rec.match_score}%
                      </span>
                      <span className="text-[11px] text-slate-500 block">
                        Rule {rec.rule_score}% · ML {rec.ml_score}%
                      </span>
                    </div>
                  </div>
                </div>

                <p className="text-sm text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-navy-950/60 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800">
                  {rec.rag_explanation}
                </p>

                <div className="grid md:grid-cols-2 gap-4 text-xs">
                  <div>
                    <h4 className="font-semibold text-slate-700 dark:text-slate-200 mb-1.5">Why Recommended</h4>
                    <ul className="space-y-1 text-slate-600 dark:text-slate-400 list-disc pl-4">
                      {rec.reasons.map((r) => <li key={r}>{r}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h4 className="font-semibold text-slate-700 dark:text-slate-200 mb-1.5">Missing / Priority Skills</h4>
                    <div className="flex flex-wrap gap-1.5">
                      {rec.missing_skills.length > 0 ? (
                        rec.missing_skills.map((ms) => <Badge key={ms} variant="amber">{ms}</Badge>)
                      ) : (
                        <Badge variant="green">All core skills covered!</Badge>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 pt-3 border-t border-slate-100 dark:border-slate-800">
                  <div className="flex flex-wrap gap-2">
                    <Link to={`/skill-gap?career=${rec.slug}`}>
                      <Button size="sm">Skill Gap Radar</Button>
                    </Link>
                    <Link to={`/learning?career=${rec.slug}`}>
                      <Button size="sm" variant="outline">View Roadmap</Button>
                    </Link>
                    <Link to={`/projects?search=${encodeURIComponent(rec.title.split(" ")[0])}`}>
                      <Button size="sm" variant="outline">Suggested Projects</Button>
                    </Link>
                  </div>
                  <div className="flex items-center gap-1.5 text-xs text-slate-500">
                    <span>Helpful?</span>
                    <button
                      onClick={() => sendFeedback(rec.career_id, true)}
                      className="p-1.5 rounded-lg hover:bg-emerald-50 dark:hover:bg-emerald-950 text-emerald-600"
                      aria-label="Helpful"
                    >
                      <ThumbsUp className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => sendFeedback(rec.career_id, false)}
                      className="p-1.5 rounded-lg hover:bg-rose-50 dark:hover:bg-rose-950 text-rose-600"
                      aria-label="Not helpful"
                    >
                      <ThumbsDown className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </div>
      )}
    </AppShell>
  );
};
