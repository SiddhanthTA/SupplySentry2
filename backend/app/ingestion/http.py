"""Bounded HTTP retrieval shared by deterministic source connectors."""

import hashlib
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, urlunsplit

import httpx

from app.models.enums import IngestionAttemptStatus

from .contracts import ResourceAttempt, RetrievedResource


MAX_RETRY_AFTER_SECONDS = 30.0
RETRYABLE_HTTP_STATUSES = {500, 502, 503, 504}


class IngestionTransportError(RuntimeError):
    def __init__(self, error_code: str, message: str) -> None:
        super().__init__(message)
        self.error_code = error_code


class ResponseTooLargeError(RuntimeError):
    pass


def safe_request_url(url: str) -> str:
    """Strip query strings and fragments before a URL is stored in logs."""
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))


def _retry_delay(retry_after: str | None, attempt_number: int) -> float:
    if retry_after:
        try:
            seconds = float(retry_after)
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(retry_after)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=UTC)
                seconds = max(
                    0.0,
                    (retry_at.astimezone(UTC) - datetime.now(UTC)).total_seconds(),
                )
            except (TypeError, ValueError, OverflowError):
                seconds = float(2 ** (attempt_number - 1))
    else:
        seconds = float(2 ** (attempt_number - 1))
    return min(max(seconds, 0.0), MAX_RETRY_AFTER_SECONDS)


def fetch_resource(
    client: httpx.Client,
    *,
    resource_key: str,
    url: str,
    file_name: str,
    on_attempt,
    max_retries: int = 2,
    max_bytes: int = 35 * 1024 * 1024,
    sleep_fn=time.sleep,
) -> RetrievedResource:
    """Fetch one complete HTTP 200 resource with bounded retries and a size cap."""
    if max_retries < 0:
        raise ValueError("max_retries cannot be negative")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")

    safe_url = safe_request_url(url)
    for attempt_number in range(1, max_retries + 2):
        started_at = datetime.now(UTC)
        status = IngestionAttemptStatus.FAILED
        http_status = None
        response_hash = None
        response_bytes = None
        retry_delay = None
        error_code = None
        error_message = None
        should_retry = False
        resource = None

        try:
            with client.stream(
                "GET",
                url,
                headers={
                    "Accept": "text/csv, text/plain, application/octet-stream",
                    "Accept-Encoding": "identity",
                },
            ) as response:
                http_status = response.status_code
                if response.status_code == 429:
                    status = IngestionAttemptStatus.RATE_LIMITED
                    error_code = "HTTP_429"
                    error_message = "Provider returned HTTP 429 (rate limited)."
                    should_retry = attempt_number <= max_retries
                    if should_retry:
                        retry_delay = _retry_delay(
                            response.headers.get("Retry-After"), attempt_number
                        )
                elif response.status_code in RETRYABLE_HTTP_STATUSES:
                    should_retry = attempt_number <= max_retries
                    status = (
                        IngestionAttemptStatus.RETRYABLE_FAILURE
                        if should_retry
                        else IngestionAttemptStatus.FAILED
                    )
                    error_code = f"HTTP_{response.status_code}"
                    error_message = f"Provider returned HTTP {response.status_code}."
                    if should_retry:
                        retry_delay = _retry_delay(None, attempt_number)
                elif response.status_code != 200:
                    error_code = f"HTTP_{response.status_code}"
                    error_message = f"Expected HTTP 200, received {response.status_code}."
                else:
                    declared = response.headers.get("Content-Length")
                    if declared:
                        try:
                            if int(declared) > max_bytes:
                                raise ResponseTooLargeError(
                                    f"Declared response exceeds {max_bytes} bytes."
                                )
                        except ValueError:
                            pass

                    chunks: list[bytes] = []
                    received = 0
                    for chunk in response.iter_bytes():
                        received += len(chunk)
                        if received > max_bytes:
                            raise ResponseTooLargeError(
                                f"Response exceeded the {max_bytes}-byte safety limit."
                            )
                        chunks.append(chunk)

                    content = b"".join(chunks)
                    if not content:
                        error_code = "EMPTY_RESPONSE"
                        error_message = "Provider returned an empty response body."
                    else:
                        response_bytes = len(content)
                        response_hash = hashlib.sha256(content).hexdigest()
                        raw_media_type = response.headers.get("Content-Type")
                        resource = RetrievedResource(
                            resource_key=resource_key,
                            url=safe_url,
                            file_name=file_name,
                            content=content,
                            media_type=(
                                raw_media_type.split(";", 1)[0].strip()
                                if raw_media_type else None
                            ),
                            content_encoding=response.headers.get("Content-Encoding"),
                            etag=response.headers.get("ETag"),
                            last_modified=response.headers.get("Last-Modified"),
                            retrieved_at=datetime.now(UTC),
                            sha256=response_hash,
                        )
                        status = IngestionAttemptStatus.SUCCEEDED
        except httpx.TimeoutException:
            status = IngestionAttemptStatus.TIMED_OUT
            error_code = "REQUEST_TIMEOUT"
            error_message = "The provider request timed out."
            should_retry = attempt_number <= max_retries
            if should_retry:
                retry_delay = _retry_delay(None, attempt_number)
        except ResponseTooLargeError as exc:
            error_code = "RESPONSE_TOO_LARGE"
            error_message = str(exc)
        except httpx.RequestError as exc:
            should_retry = attempt_number <= max_retries
            status = (
                IngestionAttemptStatus.RETRYABLE_FAILURE
                if should_retry else IngestionAttemptStatus.FAILED
            )
            error_code = "NETWORK_ERROR"
            error_message = type(exc).__name__
            if should_retry:
                retry_delay = _retry_delay(None, attempt_number)

        on_attempt(
            ResourceAttempt(
                resource_key=resource_key,
                request_url=safe_url,
                attempt_number=attempt_number,
                status=status,
                started_at=started_at,
                completed_at=datetime.now(UTC),
                http_status=http_status,
                response_sha256=response_hash,
                response_bytes=response_bytes,
                retry_delay_seconds=retry_delay,
                error_code=error_code,
                error_message=error_message,
            )
        )

        if resource is not None:
            return resource
        if should_retry:
            sleep_fn(retry_delay or 0.0)
            continue
        raise IngestionTransportError(
            error_code or "RETRIEVAL_FAILED",
            error_message or "The provider resource could not be retrieved.",
        )

    raise IngestionTransportError(
        "RETRIEVAL_FAILED", "The provider resource could not be retrieved."
    )
