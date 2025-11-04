"""Setup script for Sterling LLM."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="sterling-llm",
    version="1.0.0",
    author="Sterling LLM Contributors",
    description="Multi-format document processing and question-answering system",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "fastapi>=0.109.0",
        "uvicorn[standard]>=0.27.0",
        "pydantic>=2.5.3",
        "pydantic-settings>=2.1.0",
        "langchain>=0.1.4",
        "langchain-community>=0.0.16",
        "langchain-openai>=0.0.5",
        "langchain-anthropic>=0.1.1",
        "pypdf>=4.0.1",
        "python-docx>=1.1.0",
        "openpyxl>=3.1.2",
        "pandas>=2.2.0",
        "python-multipart>=0.0.6",
        "chromadb>=0.4.22",
        "sentence-transformers>=2.3.1",
        "openai>=1.10.0",
        "anthropic>=0.8.1",
        "tiktoken>=0.5.2",
        "sqlalchemy>=2.0.25",
        "python-dotenv>=1.0.1",
        "httpx>=0.26.0",
        "tenacity>=8.2.3",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.4",
            "pytest-asyncio>=0.23.3",
            "black>=24.1.1",
            "flake8>=7.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "sterling-llm=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
