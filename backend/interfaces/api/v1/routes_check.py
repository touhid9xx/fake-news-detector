"""Sync classification route."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from application.use_cases.classify_article import ClassifyArticleUseCase
from composition.container import Container
from domain.value_objects import Article
from interfaces.deps import get_container
from interfaces.schemas.check import CheckRequest, CheckResponse

router = APIRouter(tags=["check"])


def _make_use_case(container: Container) -> ClassifyArticleUseCase:
    return ClassifyArticleUseCase(
        predictor=container.predictor,
        cache=container.cache,
        cache_ttl_seconds=container.settings.cache_ttl_seconds,
    )


@router.post("/check", response_model=CheckResponse)
async def check_article(
    body: CheckRequest,
    container: Container = Depends(get_container),
) -> CheckResponse:
    use_case = _make_use_case(container)
    article = Article(text=body.text)
    prediction = await use_case.execute(article)
    return CheckResponse(
        label=prediction.verdict.value,
        confidence=prediction.confidence,
        model_version=prediction.model_version,
    )
