"""JWT signing helpers for authenticated Upbit endpoints."""

from __future__ import annotations

import uuid
from collections.abc import Mapping, Sequence
from hashlib import sha512
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode

import jwt

if TYPE_CHECKING:
    from upbit_cli.config import UpbitConfig


class JWTBuilder:
    """Build per-request Upbit Bearer JWTs."""

    def __init__(self, config: UpbitConfig) -> None:
        self._config = config

    def build_token(self, query: Mapping[str, Any] | None = None) -> str:
        self._config.require_auth()
        payload: dict[str, str] = {
            "access_key": str(self._config.access_key),
            "nonce": str(uuid.uuid4()),
        }
        query_string = _build_query_string(query)
        if query_string:
            payload["query_hash"] = sha512(query_string.encode("utf-8")).hexdigest()
            payload["query_hash_alg"] = "SHA512"
        return str(jwt.encode(payload, str(self._config.secret_key), algorithm="HS256"))

    def build_auth_header(self, query: Mapping[str, Any] | None = None) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.build_token(query)}"}


def _build_query_string(query: Mapping[str, Any] | None) -> str:
    if not query:
        return ""
    encoded: list[tuple[str, str]] = []
    for key, value in query.items():
        if value is None:
            continue
        if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
            encoded.extend((key, _stringify(item)) for item in value)
            continue
        encoded.append((key, _stringify(value)))
    return urlencode(encoded, doseq=True)


def _stringify(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
