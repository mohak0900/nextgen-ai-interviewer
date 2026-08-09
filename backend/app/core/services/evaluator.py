from app.core.langchain_pipeline.chains import invoke_evaluation_chain
from app.core.langchain_pipeline.retriever import retrieve_context
from app.core.schemas.evaluation import AnswerEvaluation
from app.core.schemas.question import GeneratedQuestion
from app.core.services.speech_features import SpeechFeatures


def evaluate_answer(
    session_id: str,
    company: str,
    role: str,
    question: GeneratedQuestion,
    transcript: str,
    speech: SpeechFeatures,
) -> AnswerEvaluation:
    

    context = retrieve_context(
        query=f"{question.question} {' '.join(question.expected_topics)}",
        session_id=session_id,
        company=company,
    )

    evaluation: AnswerEvaluation = invoke_evaluation_chain(
        {
            "company": company,
            "role": role,
            "question": question.question,
            "category": question.category.value,
            "difficulty": question.difficulty.value,
            "expected_topics": (
                ", ".join(question.expected_topics)
                or "none specified"
            ),
            "transcript": transcript,
            "filler_word_count": speech.filler_word_count,
            "average_pause_seconds": speech.average_pause_seconds,
            "speaking_rate_wpm": speech.speaking_rate_wpm,
            "retrieved_context": context.as_prompt_text(),
        }
    )

    # Populate deterministic speech metrics.
    evaluation.confidence_analysis.filler_word_count = (
        speech.filler_word_count
    )
    evaluation.confidence_analysis.filler_word_rate_per_min = (
        speech.filler_word_rate_per_min
    )
    evaluation.confidence_analysis.average_pause_seconds = (
        speech.average_pause_seconds
    )
    evaluation.confidence_analysis.speaking_rate_wpm = (
        speech.speaking_rate_wpm
    )

    return evaluation


def is_weak_answer(
    evaluation: AnswerEvaluation,
    threshold: float = 6.0,
) -> bool:
    return evaluation.overall_answer_score < threshold