from datetime import datetime

from pydantic import BaseModel, Field


class ScoreBreakdown(BaseModel):
    overall_score: float = Field(..., ge=0, le=10)
    technical_score: float = Field(..., ge=0, le=10)
    behavioral_score: float = Field(..., ge=0, le=10)
    grammar_communication_score: float = Field(..., ge=0, le=10)
    


class QuestionBreakdown(BaseModel):
    question_id: str
    question: str
    category: str
    difficulty: str
    transcript: str
    evaluation: dict


class ReportNarrative(BaseModel):


    strengths: list[str] = Field(
        default_factory=list,
        description="At most 3 short bullet points.",
    )

    weaknesses: list[str] = Field(
        default_factory=list,
        description="At most 3 short bullet points.",
    )

    areas_of_improvement: list[str] = Field(
        default_factory=list,
        description="At most 3 short bullet points.",
    )


class InterviewReport(BaseModel):
    

    session_id: str
    candidate_name: str | None = None

    company: str
    role: str
    interview_round: str

    generated_at: datetime = Field(default_factory=datetime.utcnow)

    total_questions: int = 0
    total_duration_seconds: int = 0

    scores: ScoreBreakdown

    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    areas_of_improvement: list[str] = Field(default_factory=list)

    question_breakdown: list[QuestionBreakdown] = Field(
        default_factory=list
    )