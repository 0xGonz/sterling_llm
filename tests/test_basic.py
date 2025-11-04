"""Basic tests for Sterling LLM."""

import pytest
from src.config import settings
from src.document_processor import DocumentLoader


def test_settings():
    """Test configuration loading."""
    assert settings is not None
    assert settings.chunk_size > 0
    assert settings.chunk_overlap >= 0


def test_supported_file_types():
    """Test supported file type detection."""
    assert DocumentLoader.is_supported("test.pdf")
    assert DocumentLoader.is_supported("test.docx")
    assert DocumentLoader.is_supported("test.csv")
    assert DocumentLoader.is_supported("test.xlsx")
    assert DocumentLoader.is_supported("test.txt")
    assert not DocumentLoader.is_supported("test.mp3")
    assert not DocumentLoader.is_supported("test.jpg")


def test_file_type_detection():
    """Test file type detection."""
    assert DocumentLoader.get_file_type("test.pdf") == "pdf"
    assert DocumentLoader.get_file_type("test.docx") == "docx"
    assert DocumentLoader.get_file_type("test.csv") == "csv"
    assert DocumentLoader.get_file_type("test.xlsx") == "excel"
    assert DocumentLoader.get_file_type("test.txt") == "text"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
