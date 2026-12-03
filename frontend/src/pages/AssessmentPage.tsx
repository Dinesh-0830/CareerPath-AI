import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CheckCircle2, ClipboardCheck, History, RefreshCw } from "lucide-react";
import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { apiRequest } from "@/services/api";
import { useLanguage } from "@/contexts/LanguageContext";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface Question {
  id: string;
  dimension: string;
  question_type: string;
  prompt: string;
  prompt_te?: string | null;
  options: string[];
  order_index: number;
}

interface AssessmentResult {
  id: string;
  attempt_number: number;
  overall_score: number;
  dimension_scores: Record<string, number>;
  strengths: string[];
  improvement_areas: string[];
  preferred_work_environment: string;
  suggested_careers: Array<{ slug: string; title: string }>;
  created_at: string;
}

export const AssessmentPage: React.FC = () => {
  const { language } = useLanguage();
  const { showToast } = useToast();
  const [questions, setQuestions] = useState<Question[]>([]);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [history, setHistory] = useState<AssessmentResult[]>([]);
  const [latest, setLatest] = useState<AssessmentResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [takingQuiz, setTakingQuiz] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [qs, hist] = await Promise.all([
        apiRequest<Question[]>("/api/assessments/questions"),
        apiRequest<AssessmentResult[]>("/api/assessments/history"),
      ]);
      setQuestions(qs);
      setHistory(hist);
      if (hist.length > 0) {
        setLatest(hist[0]);
      } else {
        setTakingQuiz(true);
      }
    } catch (err) {
      showToast("Failed to load assessment", err instanceof Error ? err.message : "Error", "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (Object.keys(answers).length < questions.length) {
      showToast("Incomplete", "Please answer all questions before submitting.", "info");
      return;
    }
    setSubmitting(true);
    try {
      const payload = {
        answers: questions.map((q) => ({
          question_id: q.id,
          selected_option_index: answers[q.id],
        })),
      };
      const result = await apiRequest<AssessmentResult>("/api/assessments/submit", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setLatest(result);
      setHistory((prev) => [result, ...prev]);
      setTakingQuiz(false);
      showToast("Assessment Completed", `Overall score: ${result.overall_score}/100`, "success");
    } catch (err) {
      showToast("Submission failed", err instanceof Error ? err.message : "Error", "error");
    } finally {
      setSubmitting(false);
    }
  };

  const radarData = latest
    ? Object.entries(latest.dimension_scores).map(([key, val]) => ({
        dimension: key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase()),
        score: val,
      }))
    : [];

  return (
    <AppShell>
      {loading ? (
        <LoadingState message="Loading interactive career assessment..." />
      ) : (
        <div className="space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-2xl font-bold flex items-center gap-2">
                <ClipboardCheck className="w-6 h-6 text-brand-600" /> Interactive Career Assessment
              </h1>
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Measures technical interests, problem-solving, analytical thinking, and preferred environment.
              </p>
            </div>
            {!takingQuiz && (
              <Button
                onClick={() => {
                  setAnswers({});
                  setTakingQuiz(true);
                }}
              >
                <RefreshCw className="w-4 h-4" /> Retake Assessment
              </Button>
            )}
          </div>

          {takingQuiz ? (
            <form onSubmit={handleSubmit} className="space-y-4">
              {questions.map((q, idx) => (
                <Card key={q.id}>
                  <div className="flex items-center justify-between mb-2">
                    <Badge variant="blue">{q.dimension.replace(/_/g, " ")}</Badge>
                    <span className="text-xs text-slate-400">
                      Question {idx + 1} / {questions.length}
                    </span>
                  </div>
                  <p className="font-semibold text-base text-slate-900 dark:text-white">
                    {language === "te" && q.prompt_te ? q.prompt_te : q.prompt}
                  </p>
                  {language === "te" && q.prompt_te && (
                    <p className="text-xs text-slate-500 mt-0.5">{q.prompt}</p>
                  )}
                  <div className="grid sm:grid-cols-2 gap-2.5 mt-4">
                    {q.options.map((opt, optIdx) => {
                      const selected = answers[q.id] === optIdx;
                      return (
                        <button
                          key={opt}
                          type="button"
                          onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: optIdx }))}
                          className={`text-left p-3.5 rounded-xl border text-sm transition-colors ${
                            selected
                              ? "border-brand-600 bg-brand-50 dark:bg-brand-950/50 text-brand-700 dark:text-accent-400 font-medium"
                              : "border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-navy-800"
                          }`}
                        >
                          {opt}
                        </button>
                      );
                    })}
                  </div>
                </Card>
              ))}
              <div className="flex justify-end gap-3">
                {history.length > 0 && (
                  <Button type="button" variant="outline" onClick={() => setTakingQuiz(false)}>
                    Cancel
                  </Button>
                )}
                <Button type="submit" loading={submitting} size="lg">
                  <CheckCircle2 className="w-4 h-4" /> Submit Assessment
                </Button>
              </div>
            </form>
          ) : (
            latest && (
              <div className="space-y-6">
                <div className="grid lg:grid-cols-2 gap-6">
                  <Card>
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <Badge variant="green">Attempt #{latest.attempt_number}</Badge>
                        <h2 className="text-xl font-bold mt-2">Overall Score: {latest.overall_score} / 100</h2>
                        <p className="text-xs text-slate-500 mt-1">
                          Preferred Work Environment: <strong>{latest.preferred_work_environment}</strong>
                        </p>
                      </div>
                    </div>

                    <div className="space-y-3 mt-4">
                      <div>
                        <h3 className="text-xs font-semibold uppercase text-slate-500 mb-1.5">Strengths</h3>
                        <div className="flex flex-wrap gap-2">
                          {latest.strengths.map((s) => (
                            <Badge key={s} variant="green">{s}</Badge>
                          ))}
                        </div>
                      </div>
                      <div>
                        <h3 className="text-xs font-semibold uppercase text-slate-500 mb-1.5">Areas to Strengthen</h3>
                        <div className="flex flex-wrap gap-2">
                          {latest.improvement_areas.length > 0 ? (
                            latest.improvement_areas.map((a) => <Badge key={a} variant="amber">{a}</Badge>)
                          ) : (
                            <span className="text-xs text-slate-500">Balanced profile across all measured dimensions.</span>
                          )}
                        </div>
                      </div>
                      <div>
                        <h3 className="text-xs font-semibold uppercase text-slate-500 mb-1.5">Suggested Career Tracks</h3>
                        <div className="flex flex-wrap gap-2">
                          {latest.suggested_careers.map((c) => (
                            <Link key={c.slug} to={`/careers?search=${encodeURIComponent(c.title)}`}>
                              <Badge variant="blue" className="cursor-pointer hover:opacity-80">{c.title}</Badge>
                            </Link>
                          ))}
                        </div>
                      </div>
                    </div>
                  </Card>

                  <Card>
                    <h2 className="font-semibold mb-2">Skill & Interest Profile Radar</h2>
                    <div className="h-72 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <RadarChart data={radarData}>
                          <PolarGrid />
                          <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 11 }} />
                          <PolarRadiusAxis domain={[0, 100]} />
                          <Radar name="Score" dataKey="score" stroke="#2563EB" fill="#2563EB" fillOpacity={0.35} />
                          <Tooltip />
                        </RadarChart>
                      </ResponsiveContainer>
                    </div>
                  </Card>
                </div>

                {history.length > 1 && (
                  <Card>
                    <h2 className="font-semibold flex items-center gap-2 mb-3">
                      <History className="w-5 h-5 text-brand-600" /> Attempt Comparison History
                    </h2>
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm text-left">
                        <thead className="text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                          <tr>
                            <th className="py-2 pr-4">Attempt</th>
                            <th className="py-2 pr-4">Overall Score</th>
                            <th className="py-2 pr-4">Strengths</th>
                            <th className="py-2 pr-4">Work Style</th>
                          </tr>
                        </thead>
                        <tbody>
                          {history.map((item) => (
                            <tr
                              key={item.id}
                              onClick={() => setLatest(item)}
                              className="border-b border-slate-100 dark:border-slate-800/60 cursor-pointer hover:bg-slate-50 dark:hover:bg-navy-800/50"
                            >
                              <td className="py-2.5 pr-4 font-medium">#{item.attempt_number}</td>
                              <td className="py-2.5 pr-4 font-semibold text-brand-600">{item.overall_score}</td>
                              <td className="py-2.5 pr-4 text-xs">{item.strengths.join(", ")}</td>
                              <td className="py-2.5 pr-4 text-xs">{item.preferred_work_environment}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </Card>
                )}
              </div>
            )
          )}
        </div>
      )}
    </AppShell>
  );
};
