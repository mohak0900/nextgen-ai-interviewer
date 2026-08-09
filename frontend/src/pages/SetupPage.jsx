import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createSession, uploadResume, uploadJobDescription } from "../api/client.js";

const ROUNDS = [
  { value: "screening", label: "Screening" },
  { value: "technical_1", label: "Technical — Round 1" },
  { value: "technical_2", label: "Technical — Round 2" },
  { value: "managerial", label: "Managerial" },
  { value: "hr", label: "HR" },
];

const DIFFICULTIES = [
  { value: "easy", label: "Easy" },
  { value: "medium", label: "Medium" },
  { value: "hard", label: "Hard" },
];

export default function SetupPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    candidate_name: "",
    company: "",
    role: "",
    interview_round: "technical_1",
    difficulty: "medium",
  });
  const [resumeFile, setResumeFile] = useState(null);
  const [jdFile, setJdFile] = useState(null);
  const [jdText, setJdText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const canSubmit = form.company.trim() && form.role.trim() && resumeFile && (jdFile || jdText.trim());

  async function handleSubmit(e) {
    e.preventDefault();
    if (!canSubmit || busy) return;
    setBusy(true);
    setError("");
    try {
      const { data: session } = await createSession(form);
      await uploadResume(session.session_id, resumeFile);
      await uploadJobDescription(session.session_id, { file: jdFile, text: jdFile ? undefined : jdText });
      navigate(`/interview/${session.session_id}`);
    } catch (err) {
      setError(err?.response?.data?.detail || "Something went wrong setting up the session.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="max-w-2xl mx-auto px-6 py-16">
      <p className="font-mono text-xs uppercase tracking-widest text-signal mb-3">Session setup</p>
      <h1 className="font-display text-4xl md:text-5xl leading-tight mb-3">
        Start your interview prep
        <br />
      </h1>
      <p className="text-ink-600 mb-10 max-w-lg">
        Upload your resume and the job description.
      </p>

      <form onSubmit={handleSubmit} className="space-y-8">
        <div className="grid grid-cols-2 gap-4">
          <Field label="Your name">
            <input
              className="input"
              value={form.candidate_name}
              onChange={(e) => setForm({ ...form, candidate_name: e.target.value })}
              placeholder="Enter your name"
            />
          </Field>
          <Field label="Interview round">
            <select
              className="input"
              value={form.interview_round}
              onChange={(e) => setForm({ ...form, interview_round: e.target.value })}
            >
              {ROUNDS.map((r) => (
                <option key={r.value} value={r.value}>{r.label}</option>
              ))}
            </select>
          </Field>
          <Field label="Company">
            <input
              className="input"
              required
              value={form.company}
              onChange={(e) => setForm({ ...form, company: e.target.value })}
              placeholder="Enter Company Name"
            />
          </Field>
          <Field label="Role">
            <input
              className="input"
              required
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
              placeholder="Enter Role"
            />
          </Field>
        </div>

        <Field label="Resume (PDF / DOCX / TXT)">
          <FileDrop file={resumeFile} onFile={setResumeFile} accept=".pdf,.docx,.txt" />
        </Field>

        <Field label="Job description">
          <div className="space-y-3">
            <FileDrop file={jdFile} onFile={setJdFile} accept=".pdf,.docx,.txt" />
            {!jdFile && (
              <textarea
                className="input min-h-[100px]"
                placeholder="…or paste the JD text here instead"
                value={jdText}
                onChange={(e) => setJdText(e.target.value)}
              />
            )}
          </div>
        </Field>

        {error && <p className="text-coral text-sm font-mono">{error}</p>}

        <button
          type="submit"
          disabled={!canSubmit || busy}
          className="w-full bg-signal text-ink-950 font-medium py-3 rounded-md
                     disabled:opacity-40 disabled:cursor-not-allowed
                     hover:bg-signal/90 transition-colors focus-ring"
        >
          {busy ? "Setting up…" : "Start interview"}
        </button>
      </form>
    </div>
  );
}

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="block text-xs font-mono uppercase tracking-widest text-ink-600 mb-2">{label}</span>
      {children}
    </label>
  );
}

function FileDrop({ file, onFile, accept }) {
  return (
    <label
      className="flex items-center justify-between border border-dashed border-ink-600 rounded-md
                 px-4 py-3 cursor-pointer hover:border-signal transition-colors focus-ring"
    >
      <span className="text-sm text-ink-600 truncate">
        {file ? file.name : "Click to choose a file"}
      </span>
      <span className="text-xs font-mono text-signal shrink-0 ml-3">Browse</span>
      <input
        type="file"
        accept={accept}
        className="hidden"
        onChange={(e) => onFile(e.target.files?.[0] || null)}
      />
    </label>
  );
}
