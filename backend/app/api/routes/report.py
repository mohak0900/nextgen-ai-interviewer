from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.schemas.enums import InterviewStatus
from app.core.services.pdf_report import build_report_pdf
from app.core.services.report_generator import generate_report
from app.db.database import get_db
from app.db.models import InterviewReportModel, InterviewSession
from app.utils.cleanup import cleanup_session_files, clear_stored_paths
from app.utils.logger import get_logger

router = APIRouter(prefix="/report", tags=["report"])
logger = get_logger(__name__)


@router.post("/{session_id}/generate")
def generate_session_report(
    session_id: str,
    db: Session = Depends(get_db),
):
    session = db.get(InterviewSession, session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found.",
        )

    if not session.questions or not any(
        q.answer for q in session.questions
    ):
        raise HTTPException(
            status_code=400,
            detail="No answered questions to report on yet.",
        )

    report = generate_report(session)

    row = (
        db.query(InterviewReportModel)
        .filter(InterviewReportModel.session_id == session_id)
        .first()
    )

    if row is None:
        row = InterviewReportModel(session_id=session_id)
        db.add(row)

    row.overall_score = report.scores.overall_score
    row.technical_score = report.scores.technical_score
    row.behavioral_score = report.scores.behavioral_score
    row.grammar_communication_score = (
        report.scores.grammar_communication_score
    )
    

    row.strengths = report.strengths
    row.weaknesses = report.weaknesses
    row.areas_of_improvement = report.areas_of_improvement

    session.status = InterviewStatus.COMPLETED.value

    db.commit()

    response = {
        "session_id": report.session_id,
        "candidate_name": report.candidate_name,
        "company": report.company,
        "role": report.role,
        "interview_round": report.interview_round,
        "total_questions": report.total_questions,
        "total_duration_seconds": report.total_duration_seconds,
        "scores": report.scores.model_dump(),
        "strengths": report.strengths,
        "weaknesses": report.weaknesses,
        "areas_of_improvement": report.areas_of_improvement,
        "question_breakdown": [
            q.model_dump()
            for q in report.question_breakdown
        ],
    }

    cleanup_session_files(session)
    clear_stored_paths(session)
    db.commit()

    logger.info(
        "Generated report for session %s (overall=%.1f)",
        session_id,
        report.scores.overall_score,
    )

    return response


@router.get("/{session_id}")
def get_report(
    session_id: str,
    db: Session = Depends(get_db),
):
    row = (
        db.query(InterviewReportModel)
        .filter(InterviewReportModel.session_id == session_id)
        .first()
    )

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        )

    return row


@router.get("/{session_id}/pdf")
def download_report_pdf(
    session_id: str,
    db: Session = Depends(get_db),
):
    session = db.get(InterviewSession, session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found.",
        )

    report = generate_report(session)

    pdf_bytes = build_report_pdf(report)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                f'attachment; filename="interview_report_{session_id}.pdf"'
            )
        },
    )