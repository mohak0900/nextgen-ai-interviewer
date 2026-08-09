from functools import lru_cache

from langchain_core.language_models import BaseChatModel

from app.config import get_settings

settings = get_settings()


@lru_cache
def get_llm(temperature: float | None = None, max_tokens: int | None = None) -> BaseChatModel:
    temp = settings.LLM_TEMPERATURE if temperature is None else temperature
    tokens = max_tokens or settings.LLM_MAX_TOKENS_EVAL

    if settings.LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=temp,
            max_retries=settings.LLM_MAX_RETRIES,
            timeout=settings.LLM_REQUEST_TIMEOUT,
            max_tokens=tokens,
        )

    from langchain_groq import ChatGroq

    return ChatGroq(
        model=settings.GROQ_MODEL,
        api_key=settings.GROQ_API_KEY,
        temperature=temp,
        max_retries=settings.LLM_MAX_RETRIES,
        timeout=settings.LLM_REQUEST_TIMEOUT,
        max_tokens=tokens,
    )
