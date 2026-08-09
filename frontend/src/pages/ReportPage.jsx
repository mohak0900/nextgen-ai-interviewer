import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  generateReport,
  endInterview,
} from "../api/client.js";
import ScoreBreakdown from "../components/ScoreBreakdown.jsx";

export default function ReportPage() {
  const { sessionId } = useParams();

  const navigate = useNavigate();

  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadReport() {
      try {
        const { data } = await generateReport(sessionId);

        if (!cancelled) {
          setReport(data);
        }
      } catch (err) {
        try {
          await new Promise((resolve) =>
            setTimeout(resolve, 2000)
          );

          const { data } = await generateReport(sessionId);

          if (!cancelled) {
            setReport(data);
            setError("");
          }
        } catch (retryError) {
          if (!cancelled) {
            setError(
              retryError?.response?.data?.detail ??
                "Couldn't generate the report."
            );
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadReport();

    return () => {
      cancelled = true;
    };
  }, [sessionId]);

  async function handleNewInterview() {
    try {
      await endInterview(sessionId);
    } catch (err) {
      console.error("Cleanup failed:", err);
    }

    navigate("/");
  }

  if (loading) {
    return (
      <p className="max-w-2xl mx-auto px-6 py-24 text-ink-600 font-mono text-sm">
        Synthesizing your report…
      </p>
    );
  }

  if (error) {
    return (
      <p className="max-w-2xl mx-auto px-6 py-24 text-coral font-mono text-sm">
        {error}
      </p>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-16 space-y-12">
      <div>
        <p className="font-mono text-xs uppercase tracking-widest text-signal mb-3">
          Final report
        </p>

        <h1 className="font-display text-4xl mb-2">
          {report.role} @ {report.company}
        </h1>

        <p className="text-ink-600 text-sm">
          {report.total_questions} questions ·{" "}
          {report.interview_round.replace(/_/g, " ")}
        </p>
      </div>

      <ScoreBreakdown scores={report.scores} />

      <ReportList
        title="Strengths"
        items={report.strengths}
        tone="mint"
      />

      <ReportList
        title="Weaknesses"
        items={report.weaknesses}
        tone="coral"
      />

      <ReportList
        title="Areas of improvement"
        items={report.areas_of_improvement}
        tone="signal"
      />

      <div className="space-y-8">
        <h2 className="font-display text-2xl">
          Question Breakdown
        </h2>

        {report.question_breakdown?.map((item, index) => (
          <div
            key={item.question_id}
            className="border border-ink-700 rounded-lg p-6 space-y-4"
          >
            <h3 className="font-display text-xl">
              Question {index + 1}
            </h3>

            <p className="text-ink-100 font-medium">
              {item.question}
            </p>

            <div>
              <h4 className="font-semibold mb-1">
                Transcript
              </h4>

              <p className="text-sm text-ink-600 whitespace-pre-wrap">
                {item.transcript}
              </p>
            </div>

            <div>
              <h4 className="font-semibold mb-2">
                Scores
              </h4>

              <ul className="list-disc list-inside text-sm space-y-1">
                <li>
                  Overall: {item.evaluation.overall_answer_score}/10
                </li>

                <li>
                  Technical:{" "}
                  {item.evaluation.technical_accuracy.score}/10
                </li>

                <li>
                  Grammar & Communication:{" "}
                  {item.evaluation.communication.score}/10
                </li>

                <li>
                  Behavioral:{" "}
                  {item.evaluation.confidence_analysis.score}/10
                </li>
              </ul>
            </div>

            <div>
              <h4 className="font-semibold">
                Technical Feedback
              </h4>

              <p className="text-sm text-ink-600">
                {item.evaluation.technical_accuracy.feedback}
              </p>
            </div>

            <div>
              <h4 className="font-semibold">
                Communication Feedback
              </h4>

              <p className="text-sm text-ink-600">
                {item.evaluation.communication.feedback}
              </p>
            </div>

          </div>
        ))}
      </div>

      <div className="pt-4 border-t border-ink-700/60">
        <button
          onClick={handleNewInterview}
          className="bg-signal text-ink-950 px-6 py-3 rounded-md font-medium hover:bg-signal/90 transition-colors focus-ring"
        >
          Start new interview
        </button>
      </div>
    </div>
  );
}

function ReportList({ title, items, tone }) {
  if (!items?.length) return null;

  const dot = {
    mint: "bg-mint",
    coral: "bg-coral",
    signal: "bg-signal",
  }[tone];

  return (
    <div>
      <h2 className="font-display text-xl mb-4">
        {title}
      </h2>

      <ul className="space-y-2">
        {items.map((item, i) => (
          <li
            key={i}
            className="flex items-start gap-3 text-sm text-ink-600"
          >
            <span
              className={`w-1.5 h-1.5 rounded-full mt-1.5 shrink-0 ${dot}`}
            />

            <span>{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}