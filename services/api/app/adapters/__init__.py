"""Job source adapters."""

from app.adapters.base import (
    FetchQuery,
    JobSourceAdapter,
    NormalizedJob,
    PostingDateResult,
    RawJobPayload,
    SourceMetadata,
    ValidationResult,
)
from app.adapters.registry import build_adapters, get_adapter, list_adapter_keys

__all__ = [
    "FetchQuery",
    "JobSourceAdapter",
    "NormalizedJob",
    "PostingDateResult",
    "RawJobPayload",
    "SourceMetadata",
    "ValidationResult",
    "build_adapters",
    "get_adapter",
    "list_adapter_keys",
]
