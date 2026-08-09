import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getNextQuestion, submitAnswer } from "../api/client.js";
import QuestionCard from "../components/QuestionCard.jsx";
import AnswerRecorder from "../components/AnswerRecorder.jsx";

export default function InterviewPage() {
  const { sessionId } = useParams();
  const navigate = useNavigate();

  const [question, setQuestion] = useState(null);
  const [index, setIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [lastFeedback, setLastFeedback] = useState(null);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");

  const hasLoadedInitial = useRef(false);

  async function loadNext() {
    setLoading(true);
    setLastFeedback(null);
    setError("");

    try {
      const { data } = await getNextQuestion(sessionId);

      if (data.done) {
        setDone(true);
      } else {
        setQuestion(data);
        setIndex((i) => i + 1);
      }
    } catch (err) {
      setError(
        err?.response?.data?.detail ??
          "Couldn't load the next question."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (hasLoadedInitial.current) return;

    hasLoadedInitial.current = true;
    loadNext();

    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  async function handleSubmit(blob) {
    setSubmitting(true);
    setError("");

    try {
      const { data } = await submitAnswer(
        question.question_id,
        blob
      );

      setLastFeedback(data);
    } catch (err) {
      setError(
        err?.response?.data?.detail ??
          "Couldn't score that answer."
      );
    } finally {
      setSubmitting(false);
    }
  }

  if (done) {
    return (
      <div className="max-w-xl mx-auto px-6 py-24 text-center">
        <p className="font-mono text-xs uppercase tracking-widest text-signal mb-3">
          Round complete
        </p>

        <h1 className="font-display text-4xl mb-6">
          That's a wrap.
        </h1>

        <button
          disabled={submitting}
          onClick={() => navigate(`/report/${sessionId}`)}
          className="bg-signal text-white px-6 py-3 rounded-md font-medium hover:bg-signal/90 transition-colors focus-ring"
        >
          View your report
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto px-6 py-14 space-y-8">
      {loading && (
        <p className="text-ink-600 font-mono text-sm">
          Preparing your next question...
        </p>
      )}

      {error && (
        <p className="text-coral font-mono text-sm">
          {error}
        </p>
      )}

      {question && !loading && (
        <QuestionCard
          question={question.question}
          category={question.category}
          index={index}
          audioUrl={question.audio_url}
        />
      )}

      {question && !lastFeedback && (
        <AnswerRecorder
          onSubmit={handleSubmit}
          disabled={submitting}
        />
      )}

      {submitting && (
        <p className="text-ink-600 font-mono text-sm">
          Scoring your answer...
        </p>
      )}

      {lastFeedback && (
        <div className="border border-mint/30 bg-mint/5 rounded-md p-6 space-y-6">

          <div className="flex items-baseline justify-between">
            <span className="font-mono text-xs uppercase tracking-widest text-mint">
              Answer scored
            </span>

            <span className="font-mono text-3xl text-mint">
              {lastFeedback.overall_answer_score}/10
            </span>
          </div>

          <div>
            <h3 className="font-semibold mb-2">
              Transcript
            </h3>

            <p className="text-sm text-ink-600 italic">
              "{lastFeedback.transcript}"
            </p>
          </div>

          <div>
            <h3 className="font-semibold mb-2">
              Scores
            </h3>

            <ul className="list-disc list-inside text-sm space-y-1">
              <li>
                Overall: {lastFeedback.overall_answer_score}/10
              </li>

              <li>
                Technical:{" "}
                {lastFeedback.evaluation.technical_accuracy.score}/10
              </li>

              <li>
                Grammar & Communication:{" "}
                {lastFeedback.evaluation.communication.score}/10
              </li>

              <li>
                Behavioral:{" "}
                {lastFeedback.evaluation.confidence_analysis.score}/10
              </li>
            </ul>
          </div>

          <div>
            <h3 className="font-semibold">
              Technical Feedback
            </h3>

            <p className="text-sm text-ink-600">
              {lastFeedback.evaluation.technical_accuracy.feedback}
            </p>
          </div>

          <div>
            <h3 className="font-semibold">
              Communication Feedback
            </h3>

            <p className="text-sm text-ink-600">
              {lastFeedback.evaluation.communication.feedback}
            </p>
          </div>

          

          

          <button
            onClick={loadNext}
            className="bg-signal text-white px-5 py-2 rounded-md font-medium hover:bg-signal/90 transition-colors focus-ring"
          >
            Next Question
          </button>
        </div>
      )}

      {question && (
        <div className="text-center pt-2">
          <button
            disabled={submitting}
            onClick={() => navigate(`/report/${sessionId}`)}
            className="text-ink-600 text-sm underline hover:text-coral transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            End interview now & get my report
          </button>
        </div>
      )}
    </div>
  );
}