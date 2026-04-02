"use client";

import { useState, useRef, useEffect } from "react";
import { api } from "@/lib/api";
import { Send, Sparkles, User } from "lucide-react";

interface Message {
  role: "user" | "assistant";
  content: string;
}

const SUGGESTIONS = [
  "Which patients need cardiac screening this quarter?",
  "Who is overdue for an echocardiogram?",
  "Which survivors received cranial radiation?",
  "List survivors with anthracyclines and mediastinal radiation.",
  "Who has the most overdue tests?",
];

export default function QueryPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Hi — I'm Vigil. Ask me anything about your survivor cohort.\n\nFor example: \"Which patients need cardiac screening this quarter?\" or \"Who is overdue for an audiogram?\"",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function handleSubmit(question?: string) {
    const q = question ?? input.trim();
    if (!q || loading) return;

    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setLoading(true);

    try {
      const r = await api.query(q);
      setMessages((prev) => [...prev, { role: "assistant", content: r.answer }]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Sorry, I couldn't reach the server. Please try again." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      {/* Header */}
      <div className="mb-5">
        <h1 className="text-xl font-bold text-brand-navy">Ask Vigil</h1>
        <p className="text-slate-400 text-sm mt-0.5">Query your survivor cohort in plain English</p>
      </div>

      {/* Suggestion chips */}
      {messages.length === 1 && (
        <div className="flex flex-wrap gap-2 mb-5">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              onClick={() => handleSubmit(s)}
              className="text-xs bg-white border border-slate-200 text-slate-600 px-3.5 py-2 rounded-xl hover:border-brand-blue/40 hover:text-brand-blue hover:bg-blue-50 transition-colors font-medium shadow-sm"
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Chat window */}
      <div className="flex-1 overflow-y-auto bg-white rounded-2xl shadow-card p-5 space-y-5 mb-4">
        {messages.map((m, i) => (
          <div key={i} className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            {m.role === "assistant" && (
              <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-brand-blue to-brand-purple flex items-center justify-center shrink-0 mt-0.5">
                <Sparkles size={14} className="text-white" />
              </div>
            )}
            <div
              className={`max-w-[78%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
                m.role === "user"
                  ? "bg-gradient-to-br from-brand-blue to-brand-purple text-white rounded-tr-sm"
                  : "bg-slate-50 text-brand-navy rounded-tl-sm border border-slate-100"
              }`}
            >
              {m.content}
            </div>
            {m.role === "user" && (
              <div className="w-8 h-8 rounded-xl bg-slate-100 flex items-center justify-center shrink-0 mt-0.5">
                <User size={14} className="text-slate-500" />
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="flex gap-3 justify-start">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-brand-blue to-brand-purple flex items-center justify-center shrink-0">
              <Sparkles size={14} className="text-white" />
            </div>
            <div className="bg-slate-50 rounded-2xl rounded-tl-sm border border-slate-100 px-4 py-3">
              <div className="flex gap-1 items-center h-4">
                <span className="w-1.5 h-1.5 bg-brand-blue/40 rounded-full animate-bounce [animation-delay:0ms]" />
                <span className="w-1.5 h-1.5 bg-brand-blue/40 rounded-full animate-bounce [animation-delay:150ms]" />
                <span className="w-1.5 h-1.5 bg-brand-blue/40 rounded-full animate-bounce [animation-delay:300ms]" />
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="flex gap-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleSubmit()}
          placeholder="Ask about your cohort..."
          disabled={loading}
          className="flex-1 px-4 py-3.5 text-sm border border-slate-200 rounded-2xl bg-white focus:outline-none focus:ring-2 focus:ring-brand-blue/20 focus:border-brand-blue/40 disabled:opacity-50 placeholder-slate-400 font-medium"
        />
        <button
          onClick={() => handleSubmit()}
          disabled={!input.trim() || loading}
          className="flex items-center gap-2 bg-brand-blue text-white px-5 py-3 rounded-2xl text-sm font-semibold hover:bg-brand-blue/90 disabled:opacity-40 transition-colors shadow-sm"
        >
          <Send size={14} />
          Send
        </button>
      </div>
    </div>
  );
}
