from functools import lru_cache

from langchain.output_parsers import OutputFixingParser
from langchain_core.output_parsers import PydanticOutputParser
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import get_settings
from app.core.langchain_pipeline.llm_factory import get_llm
from app.core.langchain_pipeline.prompts import (
    evaluation_prompt,
    question_generation_prompt,
    report_prompt,
)
from app.core.schemas.evaluation import AnswerEvaluation
from app.core.schemas.question import GeneratedQuestion
from app.core.schemas.report import ReportNarrative

settings = get_settings()

_question_base_parser = PydanticOutputParser(
    pydantic_object=GeneratedQuestion
)

_evaluation_base_parser = PydanticOutputParser(
    pydantic_object=AnswerEvaluation
)

_report_base_parser = PydanticOutputParser(
    pydantic_object=ReportNarrative
)


def _fixing(
    parser: PydanticOutputParser,
    max_tokens: int,
) -> OutputFixingParser:
    return OutputFixingParser.from_llm(
        parser=parser,
        llm=get_llm(
            temperature=0,
            max_tokens=max_tokens,
        ),
    )


@lru_cache
def build_question_chain():
    parser = _fixing(
        _question_base_parser,
        settings.LLM_MAX_TOKENS_QUESTION,
    )

    return (
        question_generation_prompt.partial(
            format_instructions=_question_base_parser.get_format_instructions()
        )
        | get_llm(
            max_tokens=settings.LLM_MAX_TOKENS_QUESTION,
        )
        | parser
    )


@lru_cache
def build_evaluation_chain():
    

    return (
        evaluation_prompt.partial(
            format_instructions=_evaluation_base_parser.get_format_instructions()
        )
        | get_llm(
            temperature=0.0,
            max_tokens=settings.LLM_MAX_TOKENS_EVAL,
        )
        | _evaluation_base_parser
    )


@lru_cache
def build_report_chain():
    parser = _fixing(
        _report_base_parser,
        settings.LLM_MAX_TOKENS_REPORT,
    )

    return (
        report_prompt.partial(
            format_instructions=_report_base_parser.get_format_instructions()
        )
        | get_llm(
            temperature=0.2,
            max_tokens=settings.LLM_MAX_TOKENS_REPORT,
        )
        | parser
    )


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=8,
    ),
)
def invoke_question_chain(
    inputs: dict,
) -> GeneratedQuestion:
    return build_question_chain().invoke(inputs)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=8,
    ),
)
def invoke_evaluation_chain(
    inputs: dict,
) -> AnswerEvaluation:
    return build_evaluation_chain().invoke(inputs)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=8,
    ),
)
def invoke_report_chain(
    inputs: dict,
) -> ReportNarrative:
    return build_report_chain().invoke(inputs)