"""Local-only Ollama embedding adapter for benchmark_memory_retrieval.py.

Required environment:
  OLLAMA_EMBED_MODEL=<installed embedding model>
Optional:
  OLLAMA_HOST=http://127.0.0.1:11434

The adapter deliberately refuses non-loopback hosts so benchmark text is not
sent to a remote endpoint by accident. It uses Ollama's POST /api/embed API.
"""
from __future__ import annotations

from functools import lru_cache
import ipaddress
import json
import math
import os
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen


def _endpoint() -> str:
    raw = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").strip()
    if "://" not in raw:
        raw = "http://" + raw
    parsed = urlsplit(raw)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("OLLAMA_HOST must be an HTTP(S) URL")
    hostname = parsed.hostname.casefold()
    try:
        loopback = ipaddress.ip_address(hostname).is_loopback
    except ValueError:
        loopback = hostname == "localhost"
    if not loopback:
        raise ValueError("Ollama embedding adapter only permits loopback hosts")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("OLLAMA_HOST must not contain credentials, query, or fragment")
    base_path = parsed.path.rstrip("/")
    return urlunsplit((parsed.scheme, parsed.netloc, base_path + "/api/embed", "", ""))


@lru_cache(maxsize=4096)
def _embed_cached(text: str, model: str, endpoint: str) -> tuple[float, ...]:
    payload = json.dumps({
        "model": model,
        "input": text,
        "truncate": False,
        "keep_alive": "5m",
    }).encode("utf-8")
    request = Request(
        endpoint,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise RuntimeError("Ollama embedding request failed") from exc
    vectors = result.get("embeddings")
    if not isinstance(vectors, list) or len(vectors) != 1 or not isinstance(vectors[0], list):
        raise RuntimeError("Ollama returned an invalid embeddings response")
    try:
        vector = tuple(float(value) for value in vectors[0])
    except (TypeError, ValueError) as exc:
        raise RuntimeError("Ollama embedding contains non-numeric values") from exc
    if not vector or not all(math.isfinite(value) for value in vector):
        raise RuntimeError("Ollama embedding must contain finite numeric values")
    return vector


def embed(text: str) -> tuple[float, ...]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("embedding input must be a non-empty string")
    model = os.environ.get("OLLAMA_EMBED_MODEL", "").strip()
    if not model:
        raise RuntimeError("set OLLAMA_EMBED_MODEL to an installed embedding model")
    return _embed_cached(text, model, _endpoint())
