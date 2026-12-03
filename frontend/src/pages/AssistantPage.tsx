import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  Bot,
  Eraser,
  History,
  MessageSquarePlus,
  RefreshCw,
  Send,
  Sparkles,
  Trash2,
  User as UserIcon,
  X,
} from "lucide-react";
import { apiRequest } from "@/services/api";
import { useLanguage } from "@/contexts/LanguageContext";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card } from "@/components/ui/Common";

interface SourceItem {
  title: string;
  category: string;
  reference: string;
}

interface ChatMessage {
  id: string;
  sender: "user" | "assistant";
  content: string;
  sources?: SourceItem[];
  is_ai_generated?: boolean;
  created_at?: string;
  detected_language?: string;
  ai_mode?: string;
  used_fallback?: boolean;
  next_steps?: string[];
}

interface ConversationSummary {
  id: string;
  title: string;
  language: string;
  updated_at?: string;
  messages: ChatMessage[];
}

interface AssistantStatus {
  ai_mode: string;
  external_llm_configured: boolean;
  languages_supported: string[];
  knowledge_counts: Record<string, number>;
}

function renderFormattedText(content: string): React.ReactNode {
  const lines = content.split("\n");
  return lines.map((line, lineIdx) => {
    const segments = line.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
    const renderedLine = segments.map((seg, segIdx) => {
      if (seg.startsWith("**") && seg.endsWith("**") && seg.length > 4) {
        return <strong key={segIdx}>{seg.slice(2, -2)}</strong>;
      }
      if (seg.startsWith("`") && seg.endsWith("`") && seg.length > 2) {
        return (
          <code key={segIdx} className="px-1.5 py-0.5 rounded bg-slate-200/80 dark:bg-navy-950 text-xs font-mono">
            {seg.slice(1, -1)}
          </code>
        );
      }
      if (seg.startsWith("_") && seg.endsWith("_") && seg.length > 2) {
        return (
          <em key={segIdx} className="opacity-85">
            {seg.slice(1, -1)}
          </em>
        );
      }
      return <React.Fragment key={segIdx}>{seg}</React.Fragment>;
    });
    return (
      <React.Fragment key={lineIdx}>
        {renderedLine}
        {lineIdx < lines.length - 1 && <br />}
      </React.Fragment>
    );
  });
}

export const AssistantPage: React.FC = () => {
  const { language, toggleLanguage } = useLanguage();
  const { showToast } = useToast();

  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [statusInfo, setStatusInfo] = useState<AssistantStatus | null>(null);

  const [input, setInput] = useState("");
  const [validationMsg, setValidationMsg] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [failedPrompt, setFailedPrompt] = useState<{ text: string; error: string } | null>(null);
  const [mobileHistoryOpen, setMobileHistoryOpen] = useState(false);

  const bottomRef = useRef<HTMLDivElement | null>(null);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);

  const scrollToBottom = useCallback(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, sending, scrollToBottom]);

  useEffect(() => {
    apiRequest<{ questions: string[] }>(`/api/assistant/suggestions?language=${language}`)
      .then((res) => setSuggestions(res.questions || []))
      .catch(() => {});
  }, [language]);

  const loadConversations = useCallback(async (selectFirstIfNone = true) => {
    setLoadingHistory(true);
    try {
      const [convs, st] = await Promise.all([
        apiRequest<ConversationSummary[]>("/api/assistant/conversations"),
        apiRequest<AssistantStatus>("/api/assistant/status").catch(() => null),
      ]);
      setConversations(convs);
      if (st) setStatusInfo(st);
      if (selectFirstIfNone && convs.length > 0) {
        setActiveConversationId((curr) => curr || convs[0].id);
        setMessages((currMsgs) => (currMsgs.length === 0 ? convs[0].messages : currMsgs));
      }
    } catch {
      // handled silently on initial fetch
    } finally {
      setLoadingHistory(false);
    }
  }, []);

  useEffect(() => {
    void loadConversations(true);
  }, [loadConversations]);

  const selectConversation = (conv: ConversationSummary) => {
    setActiveConversationId(conv.id);
    setMessages(conv.messages || []);
    setFailedPrompt(null);
    setValidationMsg(null);
    setMobileHistoryOpen(false);
  };

  const handleNewChat = async () => {
    setFailedPrompt(null);
    setValidationMsg(null);
    try {
      const created = await apiRequest<ConversationSummary>("/api/assistant/conversations", {
        method: "POST",
        body: JSON.stringify({ title: "New Career Chat", language }),
      });
      setConversations((prev) => [created, ...prev]);
      setActiveConversationId(created.id);
      setMessages([]);
      setMobileHistoryOpen(false);
      inputRef.current?.focus();
    } catch (err) {
      showToast("New Chat Error", err instanceof Error ? err.message : "Could not create chat", "error");
    }
  };

  const handleClearChat = async () => {
    setFailedPrompt(null);
    setValidationMsg(null);
    if (!activeConversationId) {
      setMessages([]);
      return;
    }
    try {
      const updated = await apiRequest<ConversationSummary>(
        `/api/assistant/conversations/${activeConversationId}/clear`,
        { method: "POST" }
      );
      setMessages([]);
      setConversations((prev) => prev.map((c) => (c.id === updated.id ? updated : c)));
      showToast(
        "Chat Cleared",
        language === "te" ? "చాట్ సందేశాలు క్లియర్ చేయబడ్డాయి." : "Conversation messages cleared.",
        "success"
      );
    } catch (err) {
      showToast("Clear Error", err instanceof Error ? err.message : "Failed to clear chat", "error");
    }
  };

  const handleDeleteConversation = async (convId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      await apiRequest(`/api/assistant/conversations/${convId}`, { method: "DELETE" });
      const remaining = conversations.filter((c) => c.id !== convId);
      setConversations(remaining);
      if (activeConversationId === convId) {
        if (remaining.length > 0) {
          setActiveConversationId(remaining[0].id);
          setMessages(remaining[0].messages || []);
        } else {
          setActiveConversationId(null);
          setMessages([]);
        }
      }
      showToast("Deleted", "Conversation removed.", "info");
    } catch (err) {
      showToast("Delete Error", err instanceof Error ? err.message : "Failed to delete conversation", "error");
    }
  };

  const sendMessage = async (textToSend?: string, isRetry = false) => {
    const rawText = textToSend ?? input;
    const content = rawText.trim();
    if (!content) {
      setValidationMsg(
        language === "te"
          ? "దయచేసి పంపే ముందు మీ ప్రశ్నను టైప్ చేయండి."
          : "Please enter a career question before sending."
      );
      return;
    }
    if (sending) return;

    setValidationMsg(null);
    setFailedPrompt(null);
    setSending(true);

    const tempId = `tmp-user-${Date.now()}`;
    if (!isRetry) {
      setMessages((prev) => [
        ...prev,
        { id: tempId, sender: "user", content, created_at: new Date().toISOString() },
      ]);
      if (!textToSend) setInput("");
    }

    try {
      const res = await apiRequest<{ conversation_id: string; title?: string; reply: ChatMessage }>(
        "/api/assistant/chat",
        {
          method: "POST",
          body: JSON.stringify({
            message: content,
            conversation_id: activeConversationId,
            language,
          }),
        }
      );

      setActiveConversationId(res.conversation_id);
      setMessages((prev) => {
        const next = [...prev, res.reply];
        setConversations((oldList) => {
          const exists = oldList.some((c) => c.id === res.conversation_id);
          const updatedItem: ConversationSummary = {
            id: res.conversation_id,
            title: res.title || content.slice(0, 60),
            language: res.reply.detected_language === "te" ? "te" : language,
            updated_at: res.reply.created_at || new Date().toISOString(),
            messages: next,
          };
          if (exists) {
            return [updatedItem, ...oldList.filter((c) => c.id !== res.conversation_id)];
          }
          return [updatedItem, ...oldList];
        });
        return next;
      });
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to get AI response.";
      setFailedPrompt({ text: content, error: message });
      showToast("Assistant Error", message, "error");
    } finally {
      setSending(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      void sendMessage();
    }
  };

  return (
    <AppShell>
      <div className="space-y-4 max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-600 to-accent-500 text-white flex items-center justify-center shadow-sm">
                <Bot className="w-5 h-5" />
              </div>
              <h1 className="text-2xl font-bold">CareerPath AI Assistant</h1>
              <Badge variant={statusInfo?.external_llm_configured ? "green" : "cyan"}>
                {statusInfo?.external_llm_configured ? statusInfo.ai_mode : "Hybrid RAG Engine"}
              </Badge>
            </div>
            <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
              {language === "te"
                ? "మీ B.Tech బ్రాంచ్, నైపుణ్యాలు & లక్ష్యాలకు అనుగుణంగా తెలుగు, ఇంగ్లీష్ మరియు మిశ్రమ (Tenglish) AI కెరీర్ మార్గదర్శి."
                : "Personalized B.Tech career mentor supporting English, తెలుగు & Mixed Telugu-English with conversation memory & grounded RAG."}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button
              size="sm"
              variant="outline"
              className="lg:hidden"
              onClick={() => setMobileHistoryOpen((v) => !v)}
            >
              <History className="w-4 h-4" /> History ({conversations.length})
            </Button>
            <Button size="sm" variant="outline" onClick={toggleLanguage}>
              {language === "en" ? "తెలుగు (Telugu)" : "English"}
            </Button>
            <Button size="sm" variant="outline" onClick={handleClearChat} disabled={messages.length === 0 || sending}>
              <Eraser className="w-4 h-4" /> Clear Chat
            </Button>
            <Button size="sm" onClick={handleNewChat} disabled={sending}>
              <MessageSquarePlus className="w-4 h-4" /> New Chat
            </Button>
          </div>
        </div>

        {/* Main Chat Layout */}
        <div className="grid lg:grid-cols-[270px,1fr] gap-4 items-stretch">
          {/* Conversation History Sidebar */}
          <Card
            className={`p-3 flex flex-col max-h-[600px] ${
              mobileHistoryOpen ? "block" : "hidden lg:flex"
            }`}
          >
            <div className="flex items-center justify-between px-1 pb-2 mb-2 border-b border-slate-200 dark:border-slate-800">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                <History className="w-3.5 h-3.5" /> Conversations
              </span>
              <button
                type="button"
                className="lg:hidden text-slate-400 hover:text-slate-600"
                onClick={() => setMobileHistoryOpen(false)}
                aria-label="Close history"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto space-y-1.5 pr-1">
              {loadingHistory && (
                <p className="text-xs text-slate-500 p-2">Loading chat history...</p>
              )}
              {!loadingHistory && conversations.length === 0 && (
                <p className="text-xs text-slate-500 p-2">
                  No past conversations yet. Start asking below or click New Chat.
                </p>
              )}
              {conversations.map((conv) => {
                const isActive = conv.id === activeConversationId;
                return (
                  <div
                    key={conv.id}
                    onClick={() => selectConversation(conv)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" || e.key === " ") selectConversation(conv);
                    }}
                    className={`group flex items-start justify-between gap-2 p-2.5 rounded-xl text-left text-xs cursor-pointer transition-colors border ${
                      isActive
                        ? "bg-brand-50 dark:bg-brand-950/50 border-brand-300 dark:border-brand-700 text-brand-800 dark:text-brand-200"
                        : "border-transparent hover:bg-slate-100 dark:hover:bg-navy-800 text-slate-700 dark:text-slate-300"
                    }`}
                  >
                    <div className="min-w-0 flex-1">
                      <p className="font-medium truncate">{conv.title || "Career Chat"}</p>
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {conv.messages?.length || 0} msgs · {conv.language.toUpperCase()}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => handleDeleteConversation(conv.id, e)}
                      aria-label="Delete conversation"
                      className="opacity-60 group-hover:opacity-100 p-1 rounded hover:bg-rose-100 dark:hover:bg-rose-950/60 hover:text-rose-600 transition-colors"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                );
              })}
            </div>

            {statusInfo && (
              <div className="mt-3 pt-2.5 border-t border-slate-200 dark:border-slate-800 text-[11px] text-slate-500">
                KB Indexed: {statusInfo.knowledge_counts.careers || 0} careers ·{" "}
                {statusInfo.knowledge_counts.projects || 0} projects ·{" "}
                {statusInfo.knowledge_counts.courses || 0} courses
              </div>
            )}
          </Card>

          {/* Active Chat Panel */}
          <Card className="flex flex-col h-[600px] p-0 overflow-hidden">
            {/* Messages Area */}
            <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-4">
              {messages.length === 0 && !sending && (
                <div className="py-6 sm:py-10 px-2 max-w-2xl mx-auto text-center space-y-5">
                  <div className="w-12 h-12 rounded-2xl bg-brand-50 dark:bg-brand-950/60 border border-brand-200 dark:border-brand-800 text-brand-600 dark:text-brand-300 flex items-center justify-center mx-auto">
                    <Sparkles className="w-6 h-6" />
                  </div>
                  <div>
                    <h2 className="text-lg font-semibold">
                      {language === "te"
                        ? "మీ వ్యక్తిగత B.Tech AI కెరీర్ అసిస్టెంట్"
                        : "Ask CareerPath AI Anything About Your B.Tech Journey"}
                    </h2>
                    <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-1">
                      {language === "te"
                        ? "తెలుగు, English లేదా Tenglish (మిశ్రమ భాష) లో సహజంగా అడగండి — మీ బ్రాంచ్, రోడ్‌మ్యాప్, కోర్సులు, ప్రాజెక్టులు, జీతాలు & GATE సమాచారం పొందండి."
                        : "Ask naturally in English, తెలుగు, or mixed Tenglish about branches (CSE, ECE, EEE, Mech, Civil, Biotech...), skills, roadmaps, resumes, projects, salaries, or GATE/Govt jobs."}
                    </p>
                  </div>
                  <div className="grid sm:grid-cols-2 gap-2.5 text-left">
                    {suggestions.map((q) => (
                      <button
                        key={q}
                        type="button"
                        onClick={() => void sendMessage(q)}
                        className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950 border border-slate-200 dark:border-slate-800 text-xs hover:border-brand-500 hover:bg-brand-50/40 dark:hover:bg-brand-950/30 transition-colors flex items-start gap-2"
                      >
                        <Sparkles className="w-3.5 h-3.5 shrink-0 mt-0.5 text-brand-600" />
                        <span>{q}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {messages.map((m) => {
                const isUser = m.sender === "user";
                return (
                  <div key={m.id} className={`flex items-end gap-2.5 ${isUser ? "justify-end" : "justify-start"}`}>
                    {!isUser && (
                      <div className="w-8 h-8 rounded-xl bg-brand-600 text-white flex items-center justify-center shrink-0">
                        <Bot className="w-4 h-4" />
                      </div>
                    )}
                    <div
                      className={`max-w-[85%] sm:max-w-[78%] rounded-2xl p-3.5 sm:p-4 text-sm leading-relaxed ${
                        isUser
                          ? "bg-brand-600 text-white rounded-br-sm"
                          : "bg-slate-100 dark:bg-navy-800 text-slate-800 dark:text-slate-100 rounded-bl-sm border border-slate-200/70 dark:border-slate-700/70"
                      }`}
                    >
                      {!isUser && (
                        <div className="flex flex-wrap items-center gap-1.5 mb-2">
                          <Badge variant="cyan">CareerPath AI</Badge>
                          {m.detected_language && (
                            <Badge variant="slate">
                              {m.detected_language === "te"
                                ? "తెలుగు"
                                : m.detected_language === "mixed"
                                ? "Telugu + English"
                                : "English"}
                            </Badge>
                          )}
                          {m.used_fallback && <Badge variant="amber">Local RAG</Badge>}
                        </div>
                      )}

                      <div className="break-words">{renderFormattedText(m.content)}</div>

                      {!isUser && m.next_steps && m.next_steps.length > 0 && (
                        <div className="mt-3 pt-2.5 border-t border-slate-200/80 dark:border-slate-700/80">
                          <p className="text-[11px] font-semibold uppercase tracking-wider text-brand-700 dark:text-accent-400 mb-1">
                            Practical Next Steps
                          </p>
                          <ul className="list-disc pl-4 space-y-0.5 text-xs">
                            {m.next_steps.map((step, i) => (
                              <li key={i}>{step}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {!isUser && m.sources && m.sources.length > 0 && (
                        <div className="mt-3 pt-2 border-t border-slate-200/80 dark:border-slate-700/80 text-[11px] text-slate-500 dark:text-slate-400">
                          <strong>Grounded Sources:</strong>{" "}
                          {m.sources.map((s) => `${s.title} (${s.category})`).join(" · ")}
                        </div>
                      )}
                    </div>
                    {isUser && (
                      <div className="w-8 h-8 rounded-xl bg-slate-200 dark:bg-navy-800 text-slate-700 dark:text-slate-200 flex items-center justify-center shrink-0">
                        <UserIcon className="w-4 h-4" />
                      </div>
                    )}
                  </div>
                );
              })}

              {/* Typing Indicator */}
              {sending && (
                <div className="flex items-end gap-2.5 justify-start" aria-live="polite" aria-label="AI is generating response">
                  <div className="w-8 h-8 rounded-xl bg-brand-600 text-white flex items-center justify-center shrink-0">
                    <Bot className="w-4 h-4" />
                  </div>
                  <div className="rounded-2xl rounded-bl-sm px-4 py-3 bg-slate-100 dark:bg-navy-800 border border-slate-200 dark:border-slate-700 flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
                    <span className="flex gap-1">
                      <span className="w-2 h-2 rounded-full bg-brand-500 animate-bounce [animation-delay:-0.3s]" />
                      <span className="w-2 h-2 rounded-full bg-brand-500 animate-bounce [animation-delay:-0.15s]" />
                      <span className="w-2 h-2 rounded-full bg-brand-500 animate-bounce" />
                    </span>
                    <span>
                      {language === "te"
                        ? "మీ ప్రొఫైల్ & కెరీర్ సమాచారాన్ని విశ్లేషిస్తోంది..."
                        : "Analyzing your profile & retrieving career knowledge..."}
                    </span>
                  </div>
                </div>
              )}

              {/* Error & Retry Box */}
              {failedPrompt && !sending && (
                <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs text-rose-700 dark:text-rose-300">
                  <div className="flex items-start gap-2">
                    <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
                    <div>
                      <p className="font-semibold">Message failed to send</p>
                      <p className="opacity-90">{failedPrompt.error}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => void sendMessage(failedPrompt.text, true)}
                    >
                      <RefreshCw className="w-3.5 h-3.5" /> Retry
                    </Button>
                    <Button size="sm" variant="ghost" onClick={() => setFailedPrompt(null)}>
                      Dismiss
                    </Button>
                  </div>
                </div>
              )}

              <div ref={bottomRef} />
            </div>

            {/* Quick Suggestion Bar when chat already has messages */}
            {messages.length > 0 && suggestions.length > 0 && (
              <div className="px-4 py-2 border-t border-slate-100 dark:border-slate-800/80 bg-slate-50/70 dark:bg-navy-950/40 flex items-center gap-2 overflow-x-auto">
                <span className="text-[11px] font-medium text-slate-400 shrink-0">Try:</span>
                {suggestions.slice(0, 3).map((q) => (
                  <button
                    key={q}
                    type="button"
                    disabled={sending}
                    onClick={() => void sendMessage(q)}
                    className="shrink-0 px-2.5 py-1 rounded-lg bg-white dark:bg-navy-900 border border-slate-200 dark:border-slate-700 text-[11px] hover:border-brand-500 transition-colors"
                  >
                    {q.length > 48 ? `${q.slice(0, 48)}...` : q}
                  </button>
                ))}
              </div>
            )}

            {/* Input Form */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                void sendMessage();
              }}
              className="p-3 sm:p-4 border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-navy-900 space-y-1.5"
            >
              {validationMsg && (
                <p className="text-xs text-rose-600 dark:text-rose-400 px-1">{validationMsg}</p>
              )}
              <div className="flex items-end gap-2">
                <textarea
                  ref={inputRef}
                  rows={2}
                  value={input}
                  onChange={(e) => {
                    setInput(e.target.value);
                    if (validationMsg) setValidationMsg(null);
                  }}
                  onKeyDown={handleKeyDown}
                  placeholder={
                    language === "te"
                      ? "మీ కెరీర్, బ్రాంచ్, స్కిల్స్, ప్రాజెక్ట్స్ లేదా GATE గురించి అడగండి... (Enter తో పంపండి)"
                      : "Ask about any B.Tech branch, skills, roadmap, projects, resume, or follow-ups... (Press Enter to send)"
                  }
                  className="flex-1 resize-none px-4 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-navy-950 text-sm outline-none focus:ring-2 focus:ring-brand-500"
                />
                <Button type="submit" loading={sending} className="h-[46px] px-4 shrink-0">
                  <Send className="w-4 h-4" />
                  <span className="hidden sm:inline">Send</span>
                </Button>
              </div>
            </form>
          </Card>
        </div>
      </div>
    </AppShell>
  );
};
