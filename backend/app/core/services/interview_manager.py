
from dataclasses import dataclass, field

from sqlalchemy.orm import Session as DBSession

from app.config import get_settings
from app.core.schemas.enums import DifficultyLevel, QuestionCategory
from app.core.schemas.evaluation import AnswerEvaluation
from app.core.schemas.question import GeneratedQuestion, QuestionRequest
from app.core.services.question_generator import generate_question, next_difficulty
from app.db.models import InterviewAnswer, InterviewQuestion, InterviewSession

settings = get_settings()

_ROUND_CATEGORY_PLAN: dict[str, list[QuestionCategory]] = {
    "screening": [QuestionCategory.RESUME_BASED, QuestionCategory.BEHAVIORAL],
    "technical_1": [QuestionCategory.TECHNICAL, QuestionCategory.CODING_DISCUSSION, QuestionCategory.RESUME_BASED],
    "technical_2": [QuestionCategory.TECHNICAL, QuestionCategory.SITUATIONAL, QuestionCategory.ROLE_SPECIFIC],
    "managerial": [QuestionCategory.BEHAVIORAL, QuestionCategory.SITUATIONAL, QuestionCategory.COMPANY_SPECIFIC],
    "hr": [QuestionCategory.BEHAVIORAL, QuestionCategory.COMPANY_SPECIFIC],
    "bar_raiser": [QuestionCategory.SITUATIONAL, QuestionCategory.COMPANY_SPECIFIC, QuestionCategory.ROLE_SPECIFIC],
}


@dataclass
class SessionMemory:
    asked_question_ids: list[str] = field(default_factory=list)
    scores: list[float] = field(default_factory=list)
    current_difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    last_transcript: str | None = None
    last_eval_summary: str | None = None


class InterviewManager:
    def __init__(self, db: DBSession, session: InterviewSession):
        self.db = db
        self.session = session
        self.memory = self._hydrate_memory()

    def _hydrate_memory(self) -> SessionMemory:
        mem = SessionMemory()
        questions = (
            self.db.query(InterviewQuestion)
            .filter(InterviewQuestion.session_id == self.session.id)
            .order_by(InterviewQuestion.sequence_number)
            .all()
        )
        for q in questions:
            mem.asked_question_ids.append(q.id)
            if q.answer:
                mem.scores.append(q.answer.overall_answer_score)
                mem.current_difficulty = DifficultyLevel(q.difficulty)
        if questions and questions[-1].answer:
            mem.last_transcript = questions[-1].answer.transcript
        return mem

    def _category_for_next(self) -> QuestionCategory | None:
        plan = _ROUND_CATEGORY_PLAN.get(self.session.interview_round, [])
        if not plan:
            return None
        return plan[len(self.memory.asked_question_ids) % len(plan)]

    def should_ask_followup(self) -> bool:
        return bool(self.memory.scores) and self.memory.scores[-1] < 6.0

    def has_reached_limit(self) -> bool:
        return len(self.memory.asked_question_ids) >= self.session.max_questions

    def generate_next_question(self) -> GeneratedQuestion:
        followup = self.should_ask_followup()
        category = QuestionCategory.FOLLOW_UP if followup else self._category_for_next()
        difficulty = next_difficulty(self.memory.scores, self.memory.current_difficulty)

        req = QuestionRequest(
            session_id=self.session.id,
            company=self.session.company,
            role=self.session.role,
            difficulty=difficulty,
            interview_round=self.session.interview_round,
            category_hint=category,
            previous_question_ids=self.memory.asked_question_ids,
            last_answer_transcript=self.memory.last_transcript if followup else None,
            last_answer_evaluation_summary=self.memory.last_eval_summary if followup else None,
        )
        question = generate_question(req)
        self.memory.current_difficulty = difficulty
        return question

    def record_answer(self, question_id: str, evaluation: AnswerEvaluation) -> None:
        self.memory.asked_question_ids.append(question_id)
        self.memory.scores.append(evaluation.overall_answer_score)
        self.memory.last_transcript = evaluation.transcript
        weak_notes = [
            m.feedback
            for m in [evaluation.technical_accuracy, evaluation.communication]
            if m.score < 6 and m.feedback
        ]
        self.memory.last_eval_summary = f"score={evaluation.overall_answer_score}; weak_areas={weak_notes[:2]}"

