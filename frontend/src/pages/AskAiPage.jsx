import { useState } from 'react'
import { Bot, Loader2, Mic, MicOff, Send, Sparkles, Volume2, VolumeX } from 'lucide-react'
import { useMatch } from '../context/MatchContext'
import { matchApi } from '../services/api'

const SUGGESTED_QUESTIONS = [
  'Who is the top scorer?',
  'How many wickets have fallen?',
  'What is the current run rate?',
  'How many runs were scored in the last over?',
  'Which batter is currently playing?',
]

export function AskAiPage() {
  const { activeMatchId } = useMatch()
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Ask me anything about the live match! Every answer is strictly grounded in real-time match statistics stored in the database.',
    },
  ])
  const [loading, setLoading] = useState(false)
  const [listening, setListening] = useState(false)
  const [speakAnswers, setSpeakAnswers] = useState(false)

  async function submitQuestion(qText) {
    const trimmed = qText.trim()
    if (!trimmed || loading) return

    setMessages((prev) => [...prev, { role: 'user', text: trimmed }])
    setQuestion('')
    setLoading(true)

    try {
      const data = await matchApi.askAi(activeMatchId || 'demo', trimmed)
      setMessages((prev) => [...prev, { role: 'assistant', text: data.answer }])
      if (speakAnswers && typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel()
        window.speechSynthesis.speak(new SpeechSynthesisUtterance(data.answer))
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: err?.response?.data?.detail || 'Unable to query match AI right now.',
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  function handleVoiceInput() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: 'Voice recognition is not supported in this browser. Please type your question.' },
      ])
      return
    }
    const recognition = new SpeechRecognition()
    recognition.lang = 'en-IN'
    recognition.interimResults = false
    recognition.maxAlternatives = 1

    recognition.onstart = () => setListening(true)
    recognition.onend = () => setListening(false)
    recognition.onerror = () => setListening(false)
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript
      if (transcript) {
        submitQuestion(transcript)
      }
    }
    recognition.start()
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Bot className="h-6 w-6 text-emerald-400" />
            Ask the Match — AI Assistant
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Fact-checked answers backed by live database match data. Zero hallucinated scores.
          </p>
        </div>

        <button
          type="button"
          onClick={() => setSpeakAnswers((v) => !v)}
          className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition-colors ${
            speakAnswers
              ? 'bg-emerald-500/15 text-emerald-300 ring-1 ring-emerald-500/40'
              : 'bg-slate-900 text-slate-300 ring-1 ring-slate-800 hover:text-white'
          }`}
        >
          {speakAnswers ? <Volume2 className="h-4 w-4" /> : <VolumeX className="h-4 w-4" />}
          {speakAnswers ? 'Voice Readout On' : 'Voice Readout Off'}
        </button>
      </div>

      {/* Suggested Questions */}
      <div className="flex flex-wrap gap-2">
        {SUGGESTED_QUESTIONS.map((q) => (
          <button
            key={q}
            type="button"
            disabled={loading}
            onClick={() => submitQuestion(q)}
            className="inline-flex items-center gap-1.5 rounded-full bg-slate-900 px-3.5 py-1.5 text-xs font-medium text-slate-200 ring-1 ring-slate-700 hover:ring-emerald-500/50 hover:text-emerald-300 transition-colors"
          >
            <Sparkles className="h-3 w-3 text-emerald-400" />
            {q}
          </button>
        ))}
      </div>

      {/* Conversation Box */}
      <section className="glass-card rounded-2xl flex flex-col h-[480px]">
        <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-4">
          {messages.map((m, idx) => (
            <div
              key={idx}
              className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[85%] sm:max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'bg-emerald-500 text-slate-950 font-medium'
                    : 'bg-slate-900 text-slate-200 ring-1 ring-slate-800'
                }`}
              >
                {m.text}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="inline-flex items-center gap-2 rounded-2xl bg-slate-900 px-4 py-3 text-sm text-slate-400 ring-1 ring-slate-800">
                <Loader2 className="h-4 w-4 animate-spin text-emerald-400" />
                Checking live match records...
              </div>
            </div>
          )}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault()
            submitQuestion(question)
          }}
          className="border-t border-slate-800 p-3 sm:p-4 flex gap-2"
        >
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question or click the mic to speak..."
            className="flex-1 rounded-xl bg-slate-900 px-4 py-2.5 text-sm text-white placeholder-slate-500 ring-1 ring-slate-700 focus:outline-none focus:ring-2 focus:ring-emerald-500"
          />
          <button
            type="button"
            aria-label={listening ? 'Listening' : 'Voice Ask the Match'}
            onClick={handleVoiceInput}
            className={`inline-flex items-center justify-center rounded-xl px-3.5 py-2.5 text-sm font-bold transition-colors ${
              listening
                ? 'bg-red-500 text-white animate-pulse'
                : 'bg-slate-800 text-slate-200 hover:bg-slate-700'
            }`}
          >
            {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
          </button>
          <button
            type="submit"
            disabled={loading || !question.trim()}
            className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
          >
            <Send className="h-4 w-4" />
            <span className="hidden sm:inline">Ask</span>
          </button>
        </form>
      </section>
    </div>
  )
}
