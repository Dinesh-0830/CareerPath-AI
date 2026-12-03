import React, { useEffect, useState } from "react";
import { Award, Bot, MessageSquare, Send } from "lucide-react";
import { apiRequest } from "@/services/api";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState } from "@/components/ui/Common";

interface InterviewQ {
  id: string;
  career_role: string;
  category: string;
  difficulty: string;
  company_tag?: string;
  question_text: string;
  options?: string[] | null;
  sample_answer: string;
}

interface EvalResult {
  score: number;
  rubric_breakdown: {
    key_concept_coverage_max_60: number;
    technical_depth_max_25: number;
    clarity_structure_max_15: number;
  };
  feedback: string;
  improved_answer_suggestion: string;
}

interface ChatTurn {
  id: string;
  turn_order: number;
  question_text: string;
  student_answer?: string | null;
  score?: number | null;
  feedback?: string | null;
  strengths: string[];
  weaknesses: string[];
  suggested_answer?: string | null;
}

interface ChatSession {
  id: string;
  role_title: string;
  category: string;
  difficulty: string;
  status: string;
  overall_score: number;
  turns: ChatTurn[];
  created_at: string;
}

export const InterviewPrepPage: React.FC = () => {
  const { showToast } = useToast();
  const [tab, setTab] = useState<"chat" | "bank">("chat");

  // Chat-Only Mock Interview state
  const [roleTitle, setRoleTitle] = useState("Full Stack Developer");
  const [chatCategory, setChatCategory] = useState<"Technical" | "HR" | "Aptitude" | "Coding">("Technical");
  const [chatDifficulty, setChatDifficulty] = useState<"beginner" | "intermediate" | "advanced">("intermediate");
  const [activeSession, setActiveSession] = useState<ChatSession | null>(null);
  const [pastSessions, setPastSessions] = useState<ChatSession[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [chatBusy, setChatBusy] = useState(false);

  // Question Bank state
  const [questions, setQuestions] = useState<InterviewQ[]>([]);
  const [category, setCategory] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const [selectedQ, setSelectedQ] = useState<InterviewQ | null>(null);
  const [answerText, setAnswerText] = useState("");
  const [evalResult, setEvalResult] = useState<EvalResult | null>(null);
  const [history, setHistory] = useState<{ total_attempts: number; average_score: number }>({
    total_attempts: 0,
    average_score: 0,
  });
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (category) params.set("category", category);
      if (difficulty) params.set("difficulty", difficulty);
      const [qs, hist, sessions] = await Promise.all([
        apiRequest<InterviewQ[]>(`/api/interviews/questions?${params.toString()}`),
        apiRequest<{ total_attempts: number; average_score: number }>("/api/interviews/history").catch(() => ({
          total_attempts: 0,
          average_score: 0,
        })),
        apiRequest<ChatSession[]>("/api/prep/mock-interview/sessions").catch(() => []),
      ]);
      setQuestions(qs);
      setHistory(hist);
      setPastSessions(sessions);
      if (qs.length > 0 && !selectedQ) setSelectedQ(qs[0]);
      if (sessions.length > 0 && !activeSession) setActiveSession(sessions[0]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, [category, difficulty]);

  const startChatSession = async (e: React.FormEvent) => {
    e.preventDefault();
    setChatBusy(true);
    try {
      const s = await apiRequest<ChatSession>("/api/prep/mock-interview/start", {
        method: "POST",
        body: JSON.stringify({ role_title: roleTitle, category: chatCategory, difficulty: chatDifficulty }),
      });
      setActiveSession(s);
      setPastSessions((prev) => [s, ...prev]);
      setChatInput("");
      showToast("Chat Interview Started", "Type your answer to Question 1 below (text-only mode).", "success");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Could not start session", "error");
    } finally {
      setChatBusy(false);
    }
  };

  const submitChatAnswer = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeSession || !chatInput.trim()) return;
    setChatBusy(true);
    try {
      const updated = await apiRequest<ChatSession>(`/api/prep/mock-interview/${activeSession.id}/answer`, {
        method: "POST",
        body: JSON.stringify({ answer: chatInput }),
      });
      setActiveSession(updated);
      setPastSessions((prev) => prev.map((x) => (x.id === updated.id ? updated : x)));
      setChatInput("");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    } finally {
      setChatBusy(false);
    }
  };

  const handleEvaluate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedQ || !answerText.trim()) return;
    setEvaluating(true);
    try {
      const res = await apiRequest<EvalResult>("/api/interviews/evaluate", {
        method: "POST",
        body: JSON.stringify({ question_id: selectedQ.id, student_answer: answerText }),
      });
      setEvalResult(res);
      showToast("Evaluated", `Simulator Score: ${res.score}/100`, "success");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Evaluation failed", "error");
    } finally {
      setEvaluating(false);
    }
  };

  const visibleTurns = activeSession
    ? activeSession.turns.filter((t, idx) => t.student_answer !== null || idx === activeSession.turns.findIndex((x) => x.student_answer === null))
    : [];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold flex items-center gap-2">
              <MessageSquare className="w-6 h-6 text-brand-600" /> AI Mock Interview (Chat Only) & Question Bank
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Interactive text-based AI interviewer with rubric feedback, strengths/weaknesses, and multi-attempt tracking.
            </p>
          </div>
          <div className="flex gap-2">
            <Button size="sm" variant={tab === "chat" ? "primary" : "outline"} onClick={() => setTab("chat")}>
              <Bot className="w-4 h-4" /> Chat Mock Interview
            </Button>
            <Button size="sm" variant={tab === "bank" ? "primary" : "outline"} onClick={() => setTab("bank")}>
              Question Bank ({history.total_attempts} attempts)
            </Button>
          </div>
        </div>

        {loading ? (
          <LoadingState message="Loading interview workspace..." />
        ) : tab === "chat" ? (
          <div className="grid lg:grid-cols-3 gap-6">
            <div className="space-y-4">
              <Card>
                <h2 className="font-semibold mb-3">Start New Text Interview</h2>
                <form onSubmit={startChatSession} className="space-y-3 text-sm">
                  <div>
                    <label className="block text-xs font-medium mb-1">Target Role</label>
                    <input value={roleTitle} onChange={(e) => setRoleTitle(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <select value={chatCategory} onChange={(e) => setChatCategory(e.target.value as "Technical" | "HR" | "Aptitude" | "Coding")} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                      <option value="Technical">Technical</option>
                      <option value="Coding">Coding</option>
                      <option value="Aptitude">Aptitude</option>
                      <option value="HR">HR</option>
                    </select>
                    <select value={chatDifficulty} onChange={(e) => setChatDifficulty(e.target.value as "beginner" | "intermediate" | "advanced")} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                      <option value="beginner">Beginner</option>
                      <option value="intermediate">Intermediate</option>
                      <option value="advanced">Advanced</option>
                    </select>
                  </div>
                  <Button type="submit" loading={chatBusy} className="w-full">Start Text Interview</Button>
                </form>
              </Card>

              <Card className="space-y-2">
                <h3 className="font-semibold text-sm">Past Chat Sessions ({pastSessions.length})</h3>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {pastSessions.map((s) => (
                    <button
                      key={s.id}
                      onClick={() => setActiveSession(s)}
                      className={`w-full text-left p-2.5 rounded-xl border text-xs ${
                        activeSession?.id === s.id ? "border-brand-600 bg-brand-50 dark:bg-brand-950/40" : "border-slate-200 dark:border-slate-800"
                      }`}
                    >
                      <div className="flex justify-between font-semibold">
                        <span>{s.role_title} ({s.category})</span>
                        <span className="text-brand-600">{s.overall_score}%</span>
                      </div>
                      <p className="text-slate-400">{s.difficulty} · {s.status}</p>
                    </button>
                  ))}
                </div>
              </Card>
            </div>

            <div className="lg:col-span-2">
              {activeSession ? (
                <Card className="flex flex-col h-[560px] p-0 overflow-hidden">
                  <div className="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
                    <div>
                      <span className="font-bold text-sm">{activeSession.role_title} — {activeSession.category}</span>
                      <span className="text-xs text-slate-500 ml-2 capitalize">({activeSession.difficulty})</span>
                    </div>
                    <Badge variant={activeSession.status === "completed" ? "green" : "blue"}>
                      Avg Score: {activeSession.overall_score}%
                    </Badge>
                  </div>

                  <div className="flex-1 overflow-y-auto p-4 space-y-4">
                    {visibleTurns.map((t) => (
                      <div key={t.id} className="space-y-2">
                        <div className="p-3.5 rounded-2xl bg-slate-100 dark:bg-navy-800 text-sm max-w-[90%]">
                          <span className="text-[11px] font-bold text-brand-600 block mb-1">AI INTERVIEWER (Q{t.turn_order})</span>
                          {t.question_text}
                        </div>
                        {t.student_answer && (
                          <>
                            <div className="p-3.5 rounded-2xl bg-brand-600 text-white text-sm ml-auto max-w-[85%]">
                              {t.student_answer}
                            </div>
                            <div className="p-3.5 rounded-2xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900 text-xs space-y-1 max-w-[92%]">
                              <div className="flex justify-between font-bold">
                                <span>Evaluation Feedback</span>
                                <span>Score: {t.score}/100</span>
                              </div>
                              <p>{t.feedback}</p>
                              <p><strong>Strengths:</strong> {t.strengths.join(" ")}</p>
                              <p><strong>Weaknesses:</strong> {t.weaknesses.join(" ") || "None"}</p>
                              {t.suggested_answer && <p><strong>Suggested Answer:</strong> {t.suggested_answer}</p>}
                            </div>
                          </>
                        )}
                      </div>
                    ))}
                  </div>

                  {activeSession.status !== "completed" ? (
                    <form onSubmit={submitChatAnswer} className="p-3 border-t border-slate-200 dark:border-slate-800 flex gap-2">
                      <input
                        value={chatInput}
                        onChange={(e) => setChatInput(e.target.value)}
                        placeholder="Type your text interview answer here..."
                        className="flex-1 px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                      />
                      <Button type="submit" loading={chatBusy}><Send className="w-4 h-4" /> Submit</Button>
                    </form>
                  ) : (
                    <div className="p-3 border-t border-slate-200 dark:border-slate-800 text-center text-xs text-emerald-600 font-semibold">
                      Session completed! Overall Score: {activeSession.overall_score}/100. Start a new session on the left to continue practicing.
                    </div>
                  )}
                </Card>
              ) : (
                <Card className="p-12 text-center text-sm text-slate-500">
                  Start a text-based AI Mock Interview on the left to practice Technical, Coding, Aptitude, or HR rounds.
                </Card>
              )}
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            <Card className="flex flex-wrap gap-3 items-center">
              <select value={category} onChange={(e) => setCategory(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                <option value="">All Categories</option>
                {["Coding", "Technical", "SQL", "Data Science", "ML", "Core Engineering", "Aptitude", "HR"].map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                <option value="">All Difficulty</option>
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </Card>
            <div className="grid lg:grid-cols-3 gap-6">
              <div className="space-y-2.5 max-h-[500px] overflow-y-auto pr-1">
                {questions.map((q) => (
                  <button
                    key={q.id}
                    onClick={() => { setSelectedQ(q); setAnswerText(""); setEvalResult(null); }}
                    className={`w-full text-left p-3.5 rounded-2xl border ${selectedQ?.id === q.id ? "border-brand-600 bg-brand-50 dark:bg-brand-950/40" : "border-slate-200 dark:border-slate-800 bg-white dark:bg-navy-900"}`}
                  >
                    <div className="flex items-center justify-between gap-2 mb-1">
                      <Badge variant="cyan">{q.category}</Badge>
                      <span className="text-[11px] uppercase text-slate-400">{q.difficulty}</span>
                    </div>
                    <p className="text-xs font-semibold line-clamp-2">{q.question_text}</p>
                  </button>
                ))}
              </div>
              <div className="lg:col-span-2">
                {selectedQ && (
                  <Card className="space-y-4">
                    <h2 className="text-lg font-bold">{selectedQ.question_text}</h2>
                    <form onSubmit={handleEvaluate} className="space-y-3">
                      <textarea rows={5} required value={answerText} onChange={(e) => setAnswerText(e.target.value)} placeholder="Type your answer..." className="w-full p-3 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
                      <Button type="submit" loading={evaluating}><Send className="w-4 h-4" /> Evaluate Answer</Button>
                    </form>
                    {evalResult && (
                      <div className="p-4 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200 dark:border-slate-800 text-xs space-y-2">
                        <p className="font-bold flex items-center gap-1"><Award className="w-4 h-4 text-brand-600" /> Score: {evalResult.score}/100</p>
                        <p>{evalResult.feedback}</p>
                        <p><strong>Suggested:</strong> {evalResult.improved_answer_suggestion}</p>
                      </div>
                    )}
                  </Card>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
};
