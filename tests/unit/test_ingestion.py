import pytest
from app.services.ingestion.pipeline import (
    _chunk, _detect_language, _extract_entities,
    _infer_memory_type, _score_importance,
)
from app.core.constants import IngestionSource, MemoryType


def test_chunk_short_content():
    result = _chunk("Hello world", max_size=1000)
    assert result == ["Hello world"]


def test_chunk_long_content():
    content = "This is sentence one. " * 100
    chunks = _chunk(content, max_size=200)
    assert len(chunks) > 1
    for c in chunks:
        assert len(c) <= 300  # some tolerance for sentence boundaries


def test_extract_entities():
    entities = _extract_entities("John Smith works at OpenAI in San Francisco.")
    assert "John Smith" in entities or "OpenAI" in entities


def test_score_importance_increases_with_keywords():
    base = _score_importance("some random text", IngestionSource.CONVERSATION)
    with_keyword = _score_importance("remember this important goal", IngestionSource.CONVERSATION)
    assert with_keyword > base


def test_score_importance_capped_at_one():
    score = _score_importance("remember important prefer goal task deadline " * 10, IngestionSource.USER_METADATA)
    assert score <= 1.0


def test_infer_memory_type_mapping():
    assert _infer_memory_type(IngestionSource.CONVERSATION) == MemoryType.EPISODIC
    assert _infer_memory_type(IngestionSource.FILE) == MemoryType.SEMANTIC
    assert _infer_memory_type(IngestionSource.AGENT_OUTPUT) == MemoryType.PROCEDURAL


def test_detect_language_english():
    lang = _detect_language("The quick brown fox jumps over the lazy dog")
    assert lang == "en"
