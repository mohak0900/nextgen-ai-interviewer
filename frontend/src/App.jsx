import { Routes, Route, Link, useLocation } from "react-router-dom";
import SetupPage from "./pages/SetupPage.jsx";
import InterviewPage from "./pages/InterviewPage.jsx";
import ReportPage from "./pages/ReportPage.jsx";

function TopBar() {
  const { pathname } = useLocation();
  return (
    <header className="border-b border-ink-700/80 bg-ink-950/90 backdrop-blur sticky top-0 z-10">
      <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 group">
          <span className="w-2.5 h-2.5 rounded-full bg-signal recording-dot" />
          <span className="font-display text-lg tracking-tight text-paper">
            Next-Gen AI<span className="text-signal"> Interviewer</span>
          </span>
        </Link>
        <nav className="font-mono text-xs uppercase tracking-widest text-ink-600">
          <span className={pathname === "/" ? "text-signal" : ""}>Setup</span>
          <span className="mx-3 text-ink-700">/</span>
          <span className={pathname.startsWith("/interview") ? "text-signal" : ""}>Interview</span>
          <span className="mx-3 text-ink-700">/</span>
          <span className={pathname.startsWith("/report") ? "text-signal" : ""}>Report</span>
        </nav>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <TopBar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<SetupPage />} />
          <Route path="/interview/:sessionId" element={<InterviewPage />} />
          <Route path="/report/:sessionId" element={<ReportPage />} />
        </Routes>
      </main>
      <footer className="border-t border-ink-700/60 py-6">
        <div className="max-w-5xl mx-auto px-6 text-xs text-ink-600 font-mono">
          AI Powered Interview Assistant.
        </div>
      </footer>
    </div>
  );
}

