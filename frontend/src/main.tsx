import React, { FormEvent, useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ClipboardList,
  FileText,
  History,
  LogOut,
  Send,
  ShieldCheck,
  Sparkles,
  Target,
  Trash2,
  UserPlus,
} from "lucide-react";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

type User = {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
};

type AuthResponse = {
  access_token: string;
  token_type: "bearer";
  user: User;
};

type Feedback = {
  id: number;
  score: number;
  strengths: string[];
  suggestions: string[];
  examples?: string[];
  created_at: string;
};

type Resume = {
  id: number;
  title: string;
  content: string;
  created_at: string;
  feedback: Feedback;
};

type AuthMode = "login" | "register";

const sampleResume = `Education
B.Tech Computer Science, 2026

Skills
Python, React, SQL, Git, REST APIs, data structures

Projects
Built a resume analyzer with FastAPI and React that scores resumes and stores feedback history.
Implemented authentication and improved dashboard load time by 35%.

Experience
Developed reusable UI components for a campus club website serving 500+ students.

Links
GitHub: github.com/yourname
LinkedIn: linkedin.com/in/yourname`;

function App() {
  const [token, setToken] = useState(() => localStorage.getItem("resume_token") ?? "");
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem("resume_user");
    return saved ? JSON.parse(saved) : null;
  });
  const [authMode, setAuthMode] = useState<AuthMode>("login");
  const [authForm, setAuthForm] = useState({ fullName: "", email: "", password: "" });
  const [title, setTitle] = useState("Student Resume");
  const [targetRole, setTargetRole] = useState("Software Engineer Intern");
  const [jobDescription, setJobDescription] = useState("");
  const [content, setContent] = useState("");
  const [history, setHistory] = useState<Resume[]>([]);
  const [activeResume, setActiveResume] = useState<Resume | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const words = useMemo(() => content.trim().split(/\s+/).filter(Boolean), [content]);
  const wordCount = words.length;
  const resumeSignals = useMemo(() => getResumeSignals(content), [content]);
  const scoreLabel = activeResume ? getScoreLabel(activeResume.feedback.score) : null;

  useEffect(() => {
    if (!token) return;
    void loadHistory(token);
  }, [token]);

  async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...options.headers,
      },
    });
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Request failed" }));
      throw new Error(error.detail ?? "Request failed");
    }
    if (response.status === 204) return undefined as T;
    return response.json();
  }

  async function loadHistory(authToken = token) {
    const response = await fetch(`${API_URL}/resumes`, {
      headers: { Authorization: `Bearer ${authToken}` },
    });
    if (response.ok) {
      const resumes = (await response.json()) as Resume[];
      setHistory(resumes);
      setActiveResume((current) => current ?? resumes[0] ?? null);
    }
  }

  async function handleAuth(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setMessage("");
    // Client-side validation: ensure password meets backend minimum length
    if (!authForm.password || authForm.password.length < 8) {
      setMessage("Password must be at least 8 characters long.");
      setLoading(false);
      return;
    }
    try {
      const body =
        authMode === "register"
          ? { email: authForm.email, password: authForm.password, full_name: authForm.fullName }
          : { email: authForm.email, password: authForm.password };
      const auth = await request<AuthResponse>(`/auth/${authMode}`, {
        method: "POST",
        body: JSON.stringify(body),
        headers: {},
      });
      localStorage.setItem("resume_token", auth.access_token);
      localStorage.setItem("resume_user", JSON.stringify(auth.user));
      setToken(auth.access_token);
      setUser(auth.user);
      setMessage("Signed in successfully.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleAnalyze(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setMessage("");
    try {
      const resume = await request<Resume>("/resumes/analyze", {
        method: "POST",
        body: JSON.stringify({
          title,
          content,
          target_role: targetRole || null,
          job_description: jobDescription || null,
        }),
      });
      setActiveResume(resume);
      setHistory((items) => [resume, ...items]);
      setMessage("Resume analyzed and saved.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not analyze resume");
    } finally {
      setLoading(false);
    }
  }

  async function handlePreview(event?: FormEvent) {
    if (event) event.preventDefault();
    setLoading(true);
    setMessage("");
    try {
      const feedback = await request<Feedback>("/resumes/preview", {
        method: "POST",
        body: JSON.stringify({
          title,
          content,
          target_role: targetRole || null,
          job_description: jobDescription || null,
        }),
      });
      const previewResume: Resume = {
        id: 0,
        title,
        content,
        created_at: new Date().toISOString(),
        feedback,
      };
      setActiveResume(previewResume);
      setMessage("Preview generated (not saved).");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not generate preview");
    } finally {
      setLoading(false);
    }
  }

  async function deleteResume(resume: Resume) {
    setLoading(true);
    setMessage("");
    try {
      await request<void>(`/resumes/${resume.id}`, { method: "DELETE" });
      setHistory((items) => items.filter((item) => item.id !== resume.id));
      setActiveResume((current) => (current?.id === resume.id ? null : current));
      setMessage("Analysis deleted.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not delete analysis");
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    localStorage.removeItem("resume_token");
    localStorage.removeItem("resume_user");
    setToken("");
    setUser(null);
    setHistory([]);
    setActiveResume(null);
  }

  return (
    <main className="app-shell">
      <section className="topbar">
        <div>
          <p className="eyebrow">Student Resume Analyzer</p>
          <h1>Review, target, and improve every resume draft.</h1>
        </div>
        {user ? (
          <button className="icon-button" onClick={logout} title="Log out">
            <LogOut size={18} />
            Log out
          </button>
        ) : null}
      </section>

      {!user ? (
        <section className="auth-layout">
          <div className="auth-intro">
            <ShieldCheck size={34} />
            <h2>Secure student workspace</h2>
            <p>Sign in to save every resume review, compare past drafts, and keep feedback tied to your account.</p>
          </div>
          <form className="panel auth-panel" onSubmit={handleAuth}>
            <div className="segmented">
              <button type="button" className={authMode === "login" ? "active" : ""} onClick={() => setAuthMode("login")}>
                Login
              </button>
              <button type="button" className={authMode === "register" ? "active" : ""} onClick={() => setAuthMode("register")}>
                Register
              </button>
            </div>
            {authMode === "register" ? (
              <label>
                Full name
                <input value={authForm.fullName} onChange={(event) => setAuthForm({ ...authForm, fullName: event.target.value })} required />
              </label>
            ) : null}
            <label>
              Email
              <input type="email" value={authForm.email} onChange={(event) => setAuthForm({ ...authForm, email: event.target.value })} required />
            </label>
            <label>
              Password
              <input
                type="password"
                value={authForm.password}
                onChange={(event) => setAuthForm({ ...authForm, password: event.target.value })}
                minLength={8}
                required
              />
            </label>
            <button className="primary" disabled={loading}>
              <UserPlus size={18} />
              {authMode === "login" ? "Sign in" : "Create account"}
            </button>
            {message ? <p className="status">{message}</p> : null}
          </form>
        </section>
      ) : (
        <section className="workspace">
          <form className="panel editor" onSubmit={handleAnalyze}>
            <div className="panel-heading">
              <FileText size={22} />
              <div>
                <h2>Resume draft</h2>
                <p>{wordCount} words</p>
              </div>
            </div>

            <div className="form-grid">
              <label>
                Resume title
                <input value={title} onChange={(event) => setTitle(event.target.value)} />
              </label>
              <label>
                Target role
                <select value={targetRole} onChange={(event) => setTargetRole(event.target.value)}>
                  <option>Software Engineer Intern</option>
                  <option>Data Analyst</option>
                  <option>Data Scientist</option>
                  <option>ML Engineer</option>
                  <option>Frontend Developer</option>
                </select>
              </label>
            </div>

            <label className="resume-field">
              Paste resume content
              <textarea
                value={content}
                onChange={(event) => setContent(event.target.value)}
                placeholder="Paste your resume sections, projects, skills, education, and experience..."
                required
                minLength={50}
              />
            </label>

            <div className="editor-actions">
              <button className="secondary" type="button" onClick={() => setContent(sampleResume)}>
                <ClipboardList size={18} />
                Load sample
              </button>
              <button className="secondary" disabled={loading} onClick={(e) => void handlePreview(e)}>
                <Target size={18} />
                Preview
              </button>
              <label className="secondary file-upload">
                Upload
                <input
                  type="file"
                  accept=".pdf,.txt"
                  onChange={async (e) => {
                    const f = e.target.files?.[0];
                    if (!f) return;
                    const body = new FormData();
                    body.append('file', f);
                    setLoading(true);
                    try {
                      const res = await fetch(`${API_URL}/resumes/upload`, {
                        method: 'POST',
                        body,
                        headers: token ? { Authorization: `Bearer ${token}` } : {},
                      });
                      const json = await res.json().catch(() => ({}));
                      if (!res.ok) {
                        throw new Error(json.detail ?? 'Upload failed');
                      }
                      setActiveResume({ id: 0, title: f.name, content: '', created_at: new Date().toISOString(), feedback: json.feedback });
                      setMessage('Uploaded and previewed file.');
                    } catch (err) {
                      setMessage(err instanceof Error ? err.message : 'Upload failed');
                    } finally {
                      setLoading(false);
                    }
                  }}
                />
              </label>
              <button className="primary" disabled={loading}>
                <Send size={18} />
                Analyze resume
              </button>
                <div style={{ display: 'inline-block', marginLeft: 8 }}>
                  <label className="secondary" style={{ cursor: 'pointer' }}>
                    Generate
                    <select onChange={async (e) => {
                      const kind = e.target.value;
                      if (!kind) return;
                      setLoading(true);
                      try {
                        const res = await fetch(`${API_URL}/resumes/generate?format=${kind}`, {
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
                          body: JSON.stringify({ title, content, target_role: targetRole, job_description: jobDescription }),
                        });
                        if (!res.ok) throw new Error('Could not generate PDF');
                        const blob = await res.blob();
                        const url = URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = `${title || 'resume'}-${kind}.pdf`;
                        document.body.appendChild(a);
                        a.click();
                        a.remove();
                        URL.revokeObjectURL(url);
                      } catch (err) {
                        setMessage(err instanceof Error ? err.message : 'Generate failed');
                      } finally {
                        setLoading(false);
                      }
                      // reset select to default
                      (e.target as HTMLSelectElement).value = '';
                    }}>
                      <option value="">Download PDF</option>
                      <option value="ats">ATS-friendly</option>
                      <option value="modern">Modern</option>
                      <option value="minimal">Minimal</option>
                    </select>
                  </label>
                </div>
            </div>

            <div className="signal-grid">
              {resumeSignals.map((signal) => (
                <span className={signal.ready ? "signal ready" : "signal"} key={signal.label}>
                  {signal.label}
                </span>
              ))}
            </div>
            {message ? <p className="status">{message}</p> : null}
          </form>

          <aside className="results">
            <div className="panel role-panel">
              <div className="panel-heading">
                <Target size={22} />
                <div>
                  <h2>Job fit</h2>
                  <p>Optional keyword context</p>
                </div>
              </div>
              <label>
                Job description
                <textarea
                  className="job-description"
                  value={jobDescription}
                  onChange={(event) => setJobDescription(event.target.value)}
                  placeholder="Paste a job description to check whether your resume reflects important terms."
                />
              </label>
            </div>

            <div className="panel">
              <div className="panel-heading">
                <Sparkles size={22} />
                <div>
                  <h2>Review</h2>
                  <p>{activeResume ? activeResume.title : "No resume analyzed yet"}</p>
                </div>
              </div>
              {activeResume ? (
                <>
                  <FeedbackView feedback={activeResume.feedback} />
                  {scoreLabel ? <p className="score-note">{scoreLabel}</p> : null}
                </>
              ) : (
                <p className="empty">Submit a resume to see feedback.</p>
              )}
            </div>

            <div className="panel history">
              <div className="panel-heading">
                <History size={22} />
                <div>
                  <h2>History</h2>
                  <p>{history.length} saved analyses</p>
                </div>
              </div>
              {history.length === 0 ? <p className="empty">Saved analyses will appear here.</p> : null}
              {history.map((resume) => (
                <div className="history-row" key={resume.id}>
                  <button type="button" onClick={() => setActiveResume(resume)}>
                    <span>{resume.title}</span>
                    <strong>{resume.feedback.score}</strong>
                  </button>
                  <button className="delete-button" type="button" onClick={() => void deleteResume(resume)} title="Delete analysis">
                    <Trash2 size={16} />
                  </button>
                </div>
              ))}
            </div>
          </aside>
        </section>
      )}
    </main>
  );
}

function FeedbackView({ feedback }: { feedback: Feedback }) {
  return (
    <div className="feedback">
      <div className="score">
        <span>{feedback.score}</span>
        <p>Resume score</p>
      </div>
      <h3>Strengths</h3>
      <ul>
        {feedback.strengths.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
      <h3>Next improvements</h3>
      <ul>
        {feedback.suggestions.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
      {feedback.examples && feedback.examples.length ? (
        <>
          <h3>Example rewrites</h3>
          <ul>
            {feedback.examples.map((ex) => (
              <li key={ex}>{ex}</li>
            ))}
          </ul>
        </>
      ) : null}
    </div>
  );
}

function getResumeSignals(content: string) {
  const text = content.toLowerCase();
  return [
    { label: "Sections", ready: ["education", "skills", "projects"].every((section) => text.includes(section)) },
    { label: "Metrics", ready: /\b\d+(\.\d+)?%?\b/.test(content) },
    { label: "Links", ready: ["github", "linkedin", "portfolio"].some((term) => text.includes(term)) },
    { label: "Action verbs", ready: ["built", "improved", "implemented", "led", "developed"].some((term) => text.includes(term)) },
  ];
}

function getScoreLabel(score: number) {
  if (score >= 85) return "Strong draft. Tune keywords and ordering for each application.";
  if (score >= 70) return "Good foundation. A few targeted details could lift recruiter confidence.";
  if (score >= 55) return "Promising start. Add clearer outcomes, links, and role-specific evidence.";
  return "Needs structure. Focus first on sections, project detail, measurable results, and links.";
}

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
