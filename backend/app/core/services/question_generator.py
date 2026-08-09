from app.core.langchain_pipeline.chains import invoke_question_chain
from app.core.langchain_pipeline.retriever import retrieve_context
from app.core.schemas.enums import DifficultyLevel
from app.core.schemas.question import GeneratedQuestion, QuestionRequest


def _retrieval_query(req: QuestionRequest) -> str:
    
    if req.last_answer_transcript:
        return f"{req.role} {req.category_hint or ''} follow up on: {req.last_answer_transcript[:400]}"
    return f"{req.company} {req.role} {req.interview_round} {req.category_hint or ''} {req.difficulty.value} interview question"


def generate_question(req: QuestionRequest) -> GeneratedQuestion:
    context = retrieve_context(query=_retrieval_query(req), session_id=req.session_id, company=req.company)

    result: GeneratedQuestion = invoke_question_chain(
        {
            "company": req.company,
            "role": req.role,
            "interview_round": req.interview_round,
            "difficulty": req.difficulty.value,
            "category_hint": req.category_hint.value if req.category_hint else "any",
            "previous_question_ids": ", ".join(req.previous_question_ids) or "none",
            "last_answer_transcript": req.last_answer_transcript or "",
            "last_answer_evaluation_summary": req.last_answer_evaluation_summary or "",
            "retrieved_context": context.as_prompt_text(),
        }
    )
    result.source_context_ids = context.as_context_ids()
    return result


def next_difficulty(previous_scores: list[float], current: DifficultyLevel) -> DifficultyLevel:
    
    if not previous_scores:
        return current
    recent = previous_scores[-2:]
    avg = sum(recent) / len(recent)

    order = [DifficultyLevel.EASY, DifficultyLevel.MEDIUM, DifficultyLevel.HARD]
    idx = order.index(current)

    if avg >= 8.0 and idx < len(order) - 1:
        return order[idx + 1]
    if avg <= 4.0 and idx > 0:
        return order[idx - 1]
    return current
