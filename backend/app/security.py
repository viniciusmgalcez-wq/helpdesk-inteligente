"""Autenticação por API key, rate limit e assinatura HMAC de rascunhos de triagem."""

from __future__ import annotations

import hashlib
import hmac
import time
from collections import defaultdict, deque
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status

from app.config import Settings, get_settings

API_KEY_HEADER = "X-API-Key"


def _constant_time_equals(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def require_api_key(
    settings: Annotated[Settings, Depends(get_settings)],
    x_api_key: Annotated[str | None, Header(alias=API_KEY_HEADER)] = None,
    authorization: Annotated[str | None, Header()] = None,
) -> str:
    expected = settings.helpdesk_api_key
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="API key não configurada no servidor (HELPDESK_API_KEY)",
        )

    provided = (x_api_key or "").strip()
    if not provided and authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() == "bearer":
            provided = token.strip()

    if not provided or not _constant_time_equals(provided, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key inválida ou ausente",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return provided


def draft_signing_secret(settings: Settings) -> bytes:
    """Deriva chave de assinatura a partir da API key (não reutiliza o valor cru)."""
    material = settings.helpdesk_api_key or "unconfigured"
    return hashlib.sha256(f"helpdesk-draft-v1:{material}".encode()).digest()


def sign_ticket_draft(
    *,
    description: str,
    urgency: str,
    category: str,
    equipment: str,
    summary: str,
    suggested_solution: str,
    confidence: float,
    model: str,
    settings: Settings | None = None,
) -> str:
    settings = settings or get_settings()
    payload = "\n".join(
        [
            description.strip(),
            urgency,
            category,
            equipment.strip(),
            summary.strip(),
            suggested_solution.strip(),
            f"{float(confidence):.6f}",
            model.strip(),
        ]
    )
    digest = hmac.new(
        draft_signing_secret(settings),
        payload.encode("utf-8"),
        hashlib.sha256,
    )
    return digest.hexdigest()


def verify_ticket_draft(
    *,
    description: str,
    urgency: str,
    category: str,
    equipment: str,
    summary: str,
    suggested_solution: str,
    confidence: float,
    model: str,
    draft_token: str,
    settings: Settings | None = None,
) -> bool:
    expected = sign_ticket_draft(
        description=description,
        urgency=urgency,
        category=category,
        equipment=equipment,
        summary=summary,
        suggested_solution=suggested_solution,
        confidence=confidence,
        model=model,
        settings=settings,
    )
    return _constant_time_equals(draft_token.strip(), expected)


class RateLimiter:
    """Janela deslizante em memória (adequado a um único processo uvicorn)."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, limit: int, window_seconds: float = 60.0) -> None:
        now = time.monotonic()
        bucket = self._hits[key]
        cutoff = now - window_seconds
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Limite de requisições excedido. Tente novamente em instantes.",
                headers={"Retry-After": "60"},
            )
        bucket.append(now)


rate_limiter = RateLimiter()


def client_id(request: Request, api_key: str | None = None) -> str:
    if api_key:
        digest = hashlib.sha256(api_key.encode()).hexdigest()[:16]
        return f"key:{digest}"
    forwarded = request.headers.get("x-real-ip") or request.headers.get("x-forwarded-for")
    if forwarded:
        return f"ip:{forwarded.split(',')[0].strip()}"
    if request.client:
        return f"ip:{request.client.host}"
    return "ip:unknown"


def enforce_rate_limit(
    request: Request,
    *,
    scope: str,
    limit: int,
    api_key: str | None = None,
) -> None:
    rate_limiter.check(f"{scope}:{client_id(request, api_key)}", limit)
