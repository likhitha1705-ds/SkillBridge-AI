import React, { useEffect, useRef, useState } from 'react';
import {
  Bot,
  Cpu,
  MessageSquare,
  Mic,
  MicOff,
  Plus,
  Send,
  Sparkles,
  Trash2,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { BadgePill, GlassCard, SectionHeader } from '../components/CyberUI';

const QUICK_PROMPTS = [
  'What should I learn today?',
  'Which skills am I missing?',
  'Which jobs match my resume?',
  'Am I ready for a software developer role?',
  'What should I improve before an interview?',
  'Recommend a project based on my skills.',
];

export default function MentorPage() {
  const { aiStatus } = useAuth();
  const [sessions, setSessions] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [interimText, setInterimText] = useState('');
  const [loading, setLoading] = useState(false);
  const [loadingSession, setLoadingSession] = useState(false);

  // Web Speech API (Module 11: Voice-Based AI Career Mentor)
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const speechSupported = Boolean(SpeechRecognition);
  const ttsSupported = 'speechSynthesis' in window;
  const [listening, setListening] = useState(false);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [voiceError, setVoiceError] = useState('');

  const recognitionRef = useRef(null);
  const baseInputRef = useRef('');
  const finalVoiceRef = useRef('');
  const interimVoiceRef = useRef('');
  const manualStopRef = useRef(false);

  const loadSessions = async () => {
    try {
      const list = await apiRequest('/mentor/sessions');
      setSessions(Array.isArray(list) ? list : []);
    } catch {
      // ignore
    }
  };

  const stopVoiceInput = (abort = false) => {
    manualStopRef.current = true;
    const rec = recognitionRef.current;
    if (rec) {
      recognitionRef.current = null;
      try {
        if (abort) rec.abort();
        else rec.stop();
      } catch {
        // ignore
      }
    }
    if (!abort && interimVoiceRef.current) {
      const merged = [baseInputRef.current, finalVoiceRef.current, interimVoiceRef.current]
        .filter(Boolean)
        .join(' ')
        .replace(/\s+/g, ' ')
        .trim();
      setInput(merged);
    }
    interimVoiceRef.current = '';
    setInterimText('');
    setListening(false);
  };

  // On mount / page refresh: load saved chats into the sidebar, keeping the active chat canvas fresh
  useEffect(() => {
    loadSessions();
    return () => {
      stopVoiceInput(true);
      if (ttsSupported) window.speechSynthesis.cancel();
    };
  }, []);

  const openSession = async (sessionId) => {
    setLoadingSession(true);
    try {
      const data = await apiRequest(`/mentor/sessions/${sessionId}`);
      setActiveSessionId(data.id);
      setMessages(data.messages || []);
    } catch {
      // ignore
    } finally {
      setLoadingSession(false);
    }
  };

  const startNewChat = () => {
    stopVoiceInput(true);
    setActiveSessionId(null);
    setMessages([]);
    setInput('');
    setInterimText('');
  };

  const deleteSession = async (e, sessionId) => {
    e.stopPropagation();
    try {
      await apiRequest(`/mentor/sessions/${sessionId}`, { method: 'DELETE' });
      setSessions((prev) => prev.filter((s) => s.id !== sessionId));
      if (activeSessionId === sessionId) {
        setActiveSessionId(null);
        setMessages([]);
      }
    } catch {
      // ignore
    }
  };

  const speakText = (text) => {
    if (!ttsSupported) return;
    window.speechSynthesis.cancel();
    const clean = text.replace(/[*#`_]/g, '');
    const utter = new SpeechSynthesisUtterance(clean);
    utter.rate = 1.02;
    window.speechSynthesis.speak(utter);
  };

  const displayedInput = [input, interimText].filter(Boolean).join(' ').trimStart();

  const sendMessage = async (textToSend) => {
    const combinedInput = [input, interimVoiceRef.current || interimText].filter(Boolean).join(' ').replace(/\s+/g, ' ').trim();
    const msg = (textToSend ?? combinedInput).trim();
    if (listening) {
      stopVoiceInput(false);
    }
    if (!msg) return;

    setLoading(true);
    setMessages((prev) => [...prev, { id: Date.now(), role: 'user', message: msg, agent_trace: [] }]);
    if (!textToSend) {
      setInput('');
      setInterimText('');
    }

    try {
      const res = await apiRequest('/mentor/ask', {
        method: 'POST',
        body: JSON.stringify({ message: msg, session_id: activeSessionId }),
      });
      if (res.session_id) {
        setActiveSessionId(res.session_id);
      }
      const assistantMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        message: res.reply,
        agent_trace: res.agent_trace || [],
        used_ollama: res.used_ollama,
      };
      setMessages((prev) => [...prev, assistantMsg]);
      loadSessions();
      if (autoSpeak) speakText(res.reply);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { id: Date.now() + 2, role: 'assistant', message: `Error: ${err.message}`, agent_trace: [] },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const toggleVoiceInput = () => {
    if (listening) {
      stopVoiceInput(false);
      return;
    }
    if (!speechSupported) {
      setVoiceError('Web Speech API is not supported in this browser; please use text input.');
      return;
    }
    setVoiceError('');
    try {
      const recognition = new SpeechRecognition();
      recognition.lang = 'en-IN';
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.maxAlternatives = 1;

      baseInputRef.current = input.trim();
      finalVoiceRef.current = '';
      interimVoiceRef.current = '';
      manualStopRef.current = false;
      recognitionRef.current = recognition;
      setListening(true);

      recognition.onresult = (event) => {
        let finalSeg = '';
        let interimSeg = '';
        for (let i = event.resultIndex; i < event.results.length; i += 1) {
          const transcript = event.results[i][0]?.transcript || '';
          if (event.results[i].isFinal) {
            finalSeg += ` ${transcript}`;
          } else {
            interimSeg += ` ${transcript}`;
          }
        }
        if (finalSeg.trim()) {
          finalVoiceRef.current = [finalVoiceRef.current, finalSeg.trim()].filter(Boolean).join(' ').trim();
          const committed = [baseInputRef.current, finalVoiceRef.current].filter(Boolean).join(' ').trim();
          setInput(committed);
        }
        const cleanInterim = interimSeg.trim();
        interimVoiceRef.current = cleanInterim;
        setInterimText(cleanInterim);
      };

      recognition.onerror = (e) => {
        if (e.error === 'aborted' && manualStopRef.current) return;
        setVoiceError(`Microphone / speech error: ${e.error}. Check mic permissions or use text fallback.`);
        interimVoiceRef.current = '';
        setInterimText('');
        setListening(false);
        recognitionRef.current = null;
      };

      recognition.onend = () => {
        if (interimVoiceRef.current) {
          const merged = [baseInputRef.current, finalVoiceRef.current, interimVoiceRef.current]
            .filter(Boolean)
            .join(' ')
            .replace(/\s+/g, ' ')
            .trim();
          setInput(merged);
          interimVoiceRef.current = '';
          setInterimText('');
        }
        setListening(false);
        recognitionRef.current = null;
      };

      recognition.start();
    } catch {
      setVoiceError('Could not access microphone. Please allow mic permissions.');
      setListening(false);
      recognitionRef.current = null;
    }
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        badge="Module 11 & 14 • Multi-Agent + Voice AI"
        title="AI Career Command Center & Voice Mentor"
        subtitle="Coordinated 6-agent architecture grounded in your actual stored profile, resume, roadmap, and interview history."
        right={
          <div className="flex items-center gap-2">
            <BadgePill tone={aiStatus?.available ? 'emerald' : 'cyan'}>
              <Cpu className="w-3.5 h-3.5" />
              {aiStatus?.available ? `Ollama: ${aiStatus.configured_model}` : 'Local NLP & Rule Engine'}
            </BadgePill>
            <button
              type="button"
              onClick={() => {
                setAutoSpeak((s) => !s);
                if (autoSpeak && ttsSupported) window.speechSynthesis.cancel();
              }}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium border flex items-center gap-1.5 ${
                autoSpeak ? 'bg-[#00D4FF]/20 border-[#00D4FF] text-white' : 'btn-ghost-neon'
              }`}
            >
              {autoSpeak ? <Volume2 className="w-3.5 h-3.5" /> : <VolumeX className="w-3.5 h-3.5" />}
              {autoSpeak ? 'Voice Output On' : 'Voice Output Off'}
            </button>
          </div>
        }
      />

      {/* Voice Compatibility & Quick Prompts */}
      <GlassCard className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#A5B4CF]">
          <span>
            Browser Voice Status:{' '}
            <strong className={speechSupported ? 'text-emerald-300' : 'text-amber-300'}>
              {speechSupported ? 'Speech-to-Text Ready' : 'Text Fallback Active (Chrome/Edge recommended for mic)'}
            </strong>
            {' • '}
            <strong className={ttsSupported ? 'text-emerald-300' : 'text-amber-300'}>
              {ttsSupported ? 'Text-to-Speech Ready' : 'TTS Unavailable'}
            </strong>
          </span>
          {voiceError && <span className="text-rose-300">{voiceError}</span>}
        </div>
        <div className="flex flex-wrap gap-2">
          {QUICK_PROMPTS.map((p) => (
            <button
              key={p}
              onClick={() => sendMessage(p)}
              disabled={loading}
              className="px-3 py-1.5 rounded-full text-xs bg-[#4169FF]/15 border border-[#4169FF]/35 text-[#C4B5FD] hover:text-white hover:border-[#00D4FF] transition-colors"
            >
              <Sparkles className="w-3 h-3 inline mr-1 text-[#00D4FF]" />
              {p}
            </button>
          ))}
        </div>
      </GlassCard>

      {/* Saved Chats Sidebar + Active Chat Workspace */}
      <div className="grid lg:grid-cols-[280px_1fr] gap-5">
        {/* Saved Chats Sidebar */}
        <GlassCard className="flex flex-col h-[540px] p-4">
          <div className="flex items-center justify-between gap-2 pb-3 mb-3 border-b border-indigo-500/20">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#C4B5FD]">
              <MessageSquare className="w-4 h-4 text-[#00D4FF]" /> Saved Chats
            </div>
            <button
              type="button"
              onClick={startNewChat}
              className="px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-[#4169FF]/25 border border-[#00D4FF]/40 text-white hover:bg-[#4169FF]/40 flex items-center gap-1"
            >
              <Plus className="w-3.5 h-3.5" /> New Chat
            </button>
          </div>

          <div className="flex-1 overflow-y-auto space-y-2 pr-1">
            {sessions.length === 0 ? (
              <p className="text-xs text-[#A5B4CF] leading-relaxed p-2">
                No saved conversations yet. Ask a question to save your chat history here.
              </p>
            ) : (
              sessions.map((s) => {
                const isActive = activeSessionId === s.id;
                return (
                  <div
                    key={s.id}
                    onClick={() => openSession(s.id)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') openSession(s.id);
                    }}
                    className={`group p-3 rounded-xl border cursor-pointer transition-all ${
                      isActive
                        ? 'bg-[#4169FF]/25 border-[#00D4FF]/60 text-white'
                        : 'bg-[#080B1A]/75 border-indigo-500/20 text-[#A5B4CF] hover:text-white hover:border-indigo-400/40'
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="text-xs font-semibold truncate flex-1">{s.title}</div>
                      <button
                        type="button"
                        onClick={(e) => deleteSession(e, s.id)}
                        title="Delete saved chat"
                        className="opacity-70 hover:opacity-100 text-rose-300 hover:text-rose-200 shrink-0"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                    <div className="text-[11px] opacity-75 truncate mt-1">{s.preview || `${s.message_count} message(s)`}</div>
                  </div>
                );
              })
            )}
          </div>
        </GlassCard>

        {/* Chat & Agent Execution Trace */}
        <GlassCard className="flex flex-col h-[540px]">
          <div className="flex-1 overflow-y-auto space-y-4 pr-2">
            {loadingSession ? (
              <div className="h-full flex items-center justify-center text-xs text-[#00D4FF] animate-pulse">
                Loading saved conversation...
              </div>
            ) : messages.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center text-[#A5B4CF] space-y-2">
                <Bot className="w-10 h-10 text-[#00D4FF]" />
                <p className="text-sm font-medium text-white">6 Specialized Career Agents Standing By</p>
                <p className="text-xs max-w-md">
                  Resume Analysis • Career Recommendation • Job Matching • Learning Roadmap • Interview Prep • Project Recommendation
                </p>
                <p className="text-[11px] text-[#C4B5FD]/80 pt-1">
                  Start a fresh conversation here — every chat is automatically saved in the Saved Chats sidebar.
                </p>
              </div>
            ) : (
              messages.map((m) => (
                <div key={m.id} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[85%] rounded-2xl p-4 text-sm space-y-3 ${
                      m.role === 'user'
                        ? 'bg-gradient-to-r from-[#4169FF] to-[#8B5CF6] text-white'
                        : 'bg-[#080B1A]/90 border border-indigo-500/25 text-slate-100'
                    }`}
                  >
                    <div className="whitespace-pre-line leading-relaxed">{m.message}</div>
                    {m.role === 'assistant' && m.agent_trace?.length > 0 && (
                      <div className="pt-2 border-t border-indigo-500/20 space-y-1.5">
                        <div className="flex items-center justify-between text-[11px] text-[#00D4FF] font-semibold">
                          <span>ORCHESTRATED AGENT TRACE ({m.agent_trace.length})</span>
                          {ttsSupported && (
                            <button onClick={() => speakText(m.message)} className="hover:underline flex items-center gap-1">
                              <Volume2 className="w-3 h-3" /> Read Aloud
                            </button>
                          )}
                        </div>
                        <div className="grid sm:grid-cols-2 gap-2">
                          {m.agent_trace.map((tr) => (
                            <div key={tr.agent} className="p-2 rounded-lg bg-[#10152B] border border-indigo-500/20 text-[11px]">
                              <div className="font-semibold text-[#C4B5FD]">{tr.agent}</div>
                              <div className="text-[#A5B4CF] mt-0.5 line-clamp-2">{tr.summary}</div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
            {loading && (
              <div className="text-xs text-[#00D4FF] animate-pulse">Orchestrator querying career agents &amp; SQLite profile...</div>
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="mt-4 pt-3 border-t border-indigo-500/20 flex items-center gap-2"
          >
            <button
              type="button"
              onClick={toggleVoiceInput}
              className={`p-3 rounded-xl border ${
                listening ? 'bg-rose-500/25 border-rose-400 text-rose-200 animate-pulse' : 'btn-ghost-neon'
              }`}
              title={listening ? 'Stop voice input' : 'Speak your question or practice spoken English'}
            >
              {listening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
            </button>
            <input
              type="text"
              value={displayedInput}
              onChange={(e) => {
                if (listening) stopVoiceInput(false);
                setInput(e.target.value);
                baseInputRef.current = e.target.value;
              }}
              placeholder="Ask about your daily learning plan, skill gaps, interview readiness, or project ideas..."
              className="flex-1 input-cyber px-4 py-2.5 text-sm"
            />
            <button type="submit" disabled={loading || !displayedInput.trim()} className="btn-neon px-5 py-2.5 rounded-xl text-sm flex items-center gap-2">
              Send <Send className="w-4 h-4" />
            </button>
          </form>
        </GlassCard>
      </div>
    </div>
  );
}
