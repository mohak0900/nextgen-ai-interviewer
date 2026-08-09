from pydantic import BaseModel, Field, field_validator


class MetricScore(BaseModel):
    
    score: float = Field(
        ...,
        ge=0,
        le=10,
        description="Score from 0 (poor) to 10 (excellent).",
    )

    feedback: str = Field(
        default="",
        description="One short sentence.",
    )

    @field_validator("score")
    @classmethod
    def round_score(cls, value: float) -> float:
        return round(value, 1)


class ConfidenceAnalysis(BaseModel):
    
    score: float = Field(
        ...,
        ge=0,
        le=10,
    )

    notes: str = Field(
        default="",
        description="One short sentence.",
    )

    filler_word_count: int = 0
    filler_word_rate_per_min: float = 0.0
    average_pause_seconds: float = 0.0
    speaking_rate_wpm: float = 0.0

    @field_validator("score")
    @classmethod
    def round_score(cls, value: float) -> float:
        return round(value, 1)


class AnswerEvaluation(BaseModel):
    
    question_id: str
    transcript: str

    technical_accuracy: MetricScore
    communication: MetricScore
    confidence_analysis: ConfidenceAnalysis

    overall_answer_score: float = Field(
        ...,
        ge=0,
        le=10,
    )

    @field_validator("overall_answer_score")
    @classmethod
    def round_overall(cls, value: float) -> float:
        return round(value, 1)