"""Shared HTTP client for Upbit REST APIs."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import httpx

from upbit_cli import __version__
from upbit_cli.api.auth import JWTBuilder
from upbit_cli.api.errors import UpbitApiError, UpbitRateLimitError, UpbitTransportError
from upbit_cli.core.rate_limiter import GroupRateLimiter

if TYPE_CHECKING:
    from collections.abc import Mapping

    from upbit_cli.config import UpbitConfig


class UpbitClient:
    """Thin synchronous client for quotation and exchange calls."""

    def __init__(
        self,
        config: UpbitConfig,
        *,
        rate_limiter: GroupRateLimiter | None = None,
        transport: httpx.BaseTransport | None = None,
        jwt_builder: JWTBuilder | None = None,
    ) -> None:
        self.config = config
        self._rate_limiter = rate_limiter or GroupRateLimiter()
        self._jwt_builder = jwt_builder or JWTBuilder(config)
        self._http = httpx.Client(
            base_url=config.base_url,
            timeout=httpx.Timeout(config.timeout_seconds, connect=5.0),
            headers={"user-agent": f"upbit-cli/{__version__}"},
            transport=transport,
        )

    def __enter__(self) -> UpbitClient:
        return self

    def __exit__(self, *_exc_info: object) -> None:
        self.close()

    def close(self) -> None:
        self._http.close()

    def get(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        auth: bool = False,
        rate_limit_group: str = "quotation",
    ) -> Any:
        return self.request(
            "GET",
            path,
            params=params,
            auth=auth,
            rate_limit_group=rate_limit_group,
        )

    def post(
        self,
        path: str,
        *,
        body: Mapping[str, Any] | None = None,
        auth: bool = False,
        rate_limit_group: str = "exchange",
    ) -> Any:
        return self.request(
            "POST",
            path,
            body=body,
            auth=auth,
            rate_limit_group=rate_limit_group,
        )

    def delete(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        auth: bool = False,
        rate_limit_group: str = "exchange",
    ) -> Any:
        return self.request(
            "DELETE",
            path,
            params=params,
            auth=auth,
            rate_limit_group=rate_limit_group,
        )

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        body: Mapping[str, Any] | None = None,
        auth: bool = False,
        rate_limit_group: str = "quotation",
    ) -> Any:
        clean_params = _clean_mapping(params)
        clean_body = _clean_mapping(body)
        headers: dict[str, str] = {}
        if auth:
            signed_payload = clean_body if clean_body is not None else clean_params
            headers.update(self._jwt_builder.build_auth_header(signed_payload))

        self._rate_limiter.acquire(rate_limit_group)
        try:
            response = self._http.request(
                method,
                path,
                params=clean_params,
                json=clean_body,
                headers=headers,
            )
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            raise UpbitTransportError(f"request failed: {exc}") from exc

        self._rate_limiter.observe(rate_limit_group, response.headers.get("Remaining-Req"))

        try:
            payload = response.json() if response.content else {}
        except ValueError as exc:
            raise UpbitTransportError("Upbit response was not valid JSON") from exc

        if response.status_code == 429:
            raise UpbitRateLimitError(
                name="rate_limit_exceeded",
                message="Upbit rate limit exceeded",
                status_code=response.status_code,
                payload=payload,
            )

        if response.is_error:
            raise _to_api_error(response.status_code, payload)
        if isinstance(payload, dict) and "error" in payload:
            raise _to_api_error(response.status_code, payload)
        return payload


def _clean_mapping(mapping: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if mapping is None:
        return None
    return {key: value for key, value in mapping.items() if value is not None}


def _to_api_error(status_code: int, payload: Any) -> UpbitApiError:
    if isinstance(payload, dict):
        error = payload.get("error")
        if isinstance(error, dict):
            name = str(error.get("name", "upbit_api_error"))
            message = str(error.get("message", "Upbit API request failed"))
            if status_code == 429:
                return UpbitRateLimitError(
                    name=name,
                    message=message,
                    status_code=status_code,
                    payload=payload,
                )
            return UpbitApiError(
                name=name,
                message=message,
                status_code=status_code,
                payload=payload,
            )
    return UpbitApiError(
        name="upbit_api_error",
        message="Upbit API request failed",
        status_code=status_code,
        payload=payload,
    )
