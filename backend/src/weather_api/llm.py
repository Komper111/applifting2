from typing import Annotated, Any

from fastapi import Depends, Request

from weather_api.errors import UnavailableError


def get_llm(request: Request) -> Any:
    """The OpenAI client the app was built with; without an API key the AI features answer 503."""
    llm = request.app.state.llm
    if llm is None:
        raise UnavailableError("The assistant is not configured")
    return llm


Llm = Annotated[Any, Depends(get_llm)]
