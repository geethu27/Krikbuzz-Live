import React, { useState } from "react";
import { MessageSquare, Send, Trash2, Loader2, Sparkles } from "lucide-react";
import { askNeuroScan, extractErrorMessage } from "../services/api";

const SUGGESTED_QUESTIONS = [
  "What is the predicted category?",
  "What are the scores for all four categories?",
  "Why was this image marked for review?",
  "Is the model certain about its prediction?",
];

export default function AskNeuroScan({ analysis, chatHistory, onUpdateChat }) {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  if (!analysis) return null;

  const submitQuestion = async (text) => {
    const trimmed = text.trim();
    if (!trimmed || loading) return;

    setError("");
    setLoading(true);
    const userMsg = { role: "user", text: trimmed };
    const nextHistory = [...chatHistory, userMsg];
    onUpdateChat(nextHistory);
    setQuestion("");

    try {
      const res = await askNeuroScan(trimmed, analysis);
      onUpdateChat([...nextHistory, { role: "assistant", text: res.answer }]);
    } catch (err) {
      setError(extractErrorMessage(err, "Failed to get an answer."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <MessageSquare className="h-5 w-5 text-teal-600" />
          <div>
            <h2 className="text-lg font-semibold text-[#0F2942]">Ask NeuroScan AI</h2>
            <p className="text-xs text-slate-500">
              Grounded in the current MRI prediction • Does not invent clinical findings
            </p>
          </div>
        </div>

        {chatHistory.length > 0 && (
          <button
            type="button"
            onClick={() => onUpdateChat([])}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-rose-50 hover:text-rose-700"
          >
            <Trash2 className="h-3.5 w-3.5" />
            Clear Chat
          </button>
        )}
      </div>

      {/* Suggested Questions */}
      <div className="mb-4 flex flex-wrap gap-2">
        {SUGGESTED_QUESTIONS.map((q) => (
          <button
            key={q}
            type="button"
            disabled={loading}
            onClick={() => submitQuestion(q)}
            className="inline-flex items-center gap-1 rounded-full border border-blue-200 bg-blue-50/70 px-3 py-1.5 text-xs font-medium text-[#0F2942] transition hover:bg-blue-100 disabled:opacity-50"
          >
            <Sparkles className="h-3 w-3 text-teal-600" />
            {q}
          </button>
        ))}
      </div>

      {/* Chat History */}
      <div className="mb-4 max-h-72 space-y-3 overflow-y-auto rounded-xl border border-slate-200 bg-slate-50 p-4">
        {chatHistory.length === 0 ? (
          <p className="text-center text-xs text-slate-500">
            Ask a question about the predicted category, confidence score, class probabilities, or review status.
          </p>
        ) : (
          chatHistory.map((msg, idx) => (
            <div
              key={idx}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[85%] whitespace-pre-line rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                  msg.role === "user"
                    ? "bg-[#0F2942] text-white"
                    : "border border-slate-200 bg-white text-slate-800 shadow-2xs"
                }`}
              >
                {msg.text}
              </div>
            </div>
          ))
        )}
        {loading && (
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Loader2 className="h-3.5 w-3.5 animate-spin" />
            Generating grounded response...
          </div>
        )}
      </div>

      {error && (
        <p className="mb-3 text-xs font-medium text-rose-700">{error}</p>
      )}

      {/* Input Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          submitQuestion(question);
        }}
        className="flex gap-2"
      >
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask about this MRI analysis..."
          className="flex-1 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-[#0F2942] focus:outline-none"
        />
        <button
          type="submit"
          disabled={!question.trim() || loading}
          className="inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
          Send
        </button>
      </form>
    </section>
  );
}
