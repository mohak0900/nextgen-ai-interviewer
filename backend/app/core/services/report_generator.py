import json
import statistics

from app.core.langchain_pipeline.chains import invoke_report_chain
from app.core.schemas.report import (
    InterviewReport,
    QuestionBreakdown,
    ReportNarrative,
    ScoreBreakdown,
)
from app.db.models import InterviewSession


def generate_report(session: InterviewSession) -> InterviewReport:
    

    overall_scores = []
    technical_scores = []
    communication_scores = []
    confidence_scores = []

    compact = []
    question_breakdown = []

    for question in session.questions:
        if not question.answer:
            continue

        e = question.answer.evaluation_json

        overall_scores.append(e["overall_answer_score"])
        technical_scores.append(e["technical_accuracy"]["score"])
        communication_scores.append(e["communication"]["score"])
        confidence_scores.append(e["confidence_analysis"]["score"])

        compact.append(
            {
                "question": question.question_text,
                "overall_score": e["overall_answer_score"],
                "technical_score": e["technical_accuracy"]["score"],
                "communication_score": e["communication"]["score"],
                "behavioral_score": e["confidence_analysis"]["score"],
                "technical_feedback": e["technical_accuracy"]["feedback"],
                "communication_feedback": e["communication"]["feedback"],
                "confidence_notes": e["confidence_analysis"]["notes"],
            }
        )

        question_breakdown.append(
            QuestionBreakdown(
                question_id=str(question.id),
                question=question.question_text,
                category=question.category,
                difficulty=question.difficulty,
                transcript=question.answer.transcript,
                evaluation=e,
            )
        )

    if not overall_scores:
        raise ValueError("No evaluated answers found.")

    scores = ScoreBreakdown(
        overall_score=round(statistics.mean(overall_scores), 1),
        technical_score=round(statistics.mean(technical_scores), 1),
        behavioral_score=round(statistics.mean(confidence_scores), 1),
        grammar_communication_score=round(
            statistics.mean(communication_scores), 1
        ),
    )

    narrative: ReportNarrative = invoke_report_chain(
        {
            "company": session.company,
            "role": session.role,
            "scores_json": json.dumps(scores.model_dump()),
            "evaluations_json": json.dumps(compact),
        }
    )

    report = InterviewReport(
        session_id=str(session.id),
        candidate_name=session.candidate_name,
        company=session.company,
        role=session.role,
        interview_round=session.interview_round,
        total_questions=len(question_breakdown),
        scores=scores,
        strengths=narrative.strengths,
        weaknesses=narrative.weaknesses,
        areas_of_improvement=narrative.areas_of_improvement,
        question_breakdown=question_breakdown,
    )

    return report