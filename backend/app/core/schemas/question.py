from pydantic import BaseModel, Field

from app.core.schemas.enums import DifficultyLevel, QuestionCategory


class GeneratedQuestion(BaseModel):
    

    question: str = Field(..., description="The interview question text, phrased naturally for TTS.")
    difficulty: DifficultyLevel = Field(..., description="Difficulty level of this question.")
    category: QuestionCategory = Field(..., description="Category the question belongs to.")
    expected_topics: list[str] = Field(
        default_factory=list,
        description="Key concepts/keywords a strong answer should touch on.",
    )
    rationale: str = Field(
        default="",
        description="Brief internal note on why this question was chosen given resume/JD/company context.",
    )
    source_context_ids: list[str] = Field(
        default_factory=list,
        description="IDs of retrieved chunks (resume/JD/company KB) that informed this question, for traceability.",
    )


class QuestionRequest(BaseModel):
    
    session_id: str
    company: str
    role: str
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    interview_round: str
    category_hint: QuestionCategory | None = None
    previous_question_ids: list[str] = Field(default_factory=list)
    last_answer_transcript: str | None = None
    last_answer_evaluation_summary: str | None = None
