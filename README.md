# 🚀 Sterling LLM

**Multi-format Document Processing and Question-Answering System**

Sterling LLM is a powerful RAG (Retrieval-Augmented Generation) system that allows you to upload documents in multiple formats and ask questions about their content. The system uses vector embeddings and large language models to provide accurate, context-aware answers based solely on your uploaded documents.

## ✨ Features

- **📄 Multi-Format Support**: Process PDF, Word (DOCX), Excel (XLSX), CSV, and text files
- **🤖 Advanced AI**: Powered by OpenAI GPT-4 or Anthropic Claude
- **🔍 Smart Search**: Vector-based semantic search for relevant information
- **📊 Financial Analysis**: Excellent for analyzing financial documents and spreadsheets
- **🎯 Accurate Answers**: Responds only based on uploaded documents, no hallucination
- **📦 Batch Processing**: Upload multiple documents and query across all of them
- **🔗 RESTful API**: Easy-to-use FastAPI backend
- **📖 Source Citations**: Every answer includes source references

## 🏗️ Architecture

```
Sterling LLM Architecture
├── Document Processing
│   ├── Multi-format loaders (PDF, DOCX, XLSX, CSV, TXT)
│   ├── Intelligent chunking with overlap
│   └── Metadata extraction
├── Vector Storage
│   ├── ChromaDB for vector embeddings
│   ├── Semantic search
│   └── Document metadata management
├── LLM Integration
│   ├── OpenAI GPT-4 / Anthropic Claude
│   ├── Custom prompt templates
│   └── RAG (Retrieval-Augmented Generation)
└── REST API
    ├── Document upload/management
    ├── Question answering
    └── Health monitoring
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- OpenAI API key or Anthropic API key
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd sterling_llm
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your API keys:
   ```env
   # Choose your LLM provider
   LLM_PROVIDER=openai  # or 'anthropic'

   # OpenAI (if using OpenAI)
   OPENAI_API_KEY=your-openai-api-key-here
   OPENAI_MODEL=gpt-4-turbo-preview
   OPENAI_EMBEDDING_MODEL=text-embedding-3-small

   # Anthropic (if using Anthropic)
   ANTHROPIC_API_KEY=your-anthropic-api-key-here
   ANTHROPIC_MODEL=claude-3-opus-20240229
   ```

5. **Start the server**
   ```bash
   python main.py
   ```

   The API will be available at `http://localhost:8000`

## 📚 Usage

### API Endpoints

#### Health Check
```bash
GET /
```

#### Upload Document
```bash
POST /upload
Content-Type: multipart/form-data

# Example with curl
curl -X POST "http://localhost:8000/upload" \
  -F "file=@/path/to/document.pdf"
```

#### List Documents
```bash
GET /documents

# Example with curl
curl "http://localhost:8000/documents"
```

#### Ask Question
```bash
POST /ask
Content-Type: application/json

{
  "question": "What is the total revenue?",
  "k": 5,
  "include_scores": true,
  "document_id": "optional-document-id"
}

# Example with curl
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic?", "k": 5}'
```

#### Delete Document
```bash
DELETE /documents/{document_id}

# Example with curl
curl -X DELETE "http://localhost:8000/documents/abc-123"
```

#### Clear All Documents
```bash
DELETE /documents

# Example with curl
curl -X DELETE "http://localhost:8000/documents"
```

### Python Examples

#### Simple Usage
```python
import requests

BASE_URL = "http://localhost:8000"

# Upload a document
with open("financial_report.pdf", "rb") as f:
    files = {"file": ("financial_report.pdf", f)}
    response = requests.post(f"{BASE_URL}/upload", files=files)
    document_id = response.json()["document_id"]

# Ask a question
response = requests.post(
    f"{BASE_URL}/ask",
    json={
        "question": "What is the total revenue?",
        "k": 5
    }
)
answer = response.json()
print(answer["answer"])
print(answer["sources"])
```

#### Financial Analysis
```python
# Upload financial documents
files = ["q1_report.xlsx", "q2_report.xlsx", "annual_summary.pdf"]
for file_path in files:
    with open(file_path, "rb") as f:
        requests.post(f"{BASE_URL}/upload", files={"file": f})

# Analyze across all documents
questions = [
    "What is the year-over-year revenue growth?",
    "What are the main expense categories?",
    "Compare Q1 and Q2 performance",
    "What are the key financial metrics?"
]

for question in questions:
    response = requests.post(
        f"{BASE_URL}/ask",
        json={"question": question, "k": 10}
    )
    print(f"Q: {question}")
    print(f"A: {response.json()['answer']}\n")
```

## 📂 Project Structure

```
sterling_llm/
├── src/
│   ├── __init__.py
│   ├── config.py                 # Configuration management
│   ├── api/
│   │   ├── __init__.py
│   │   ├── app.py               # FastAPI application
│   │   └── models.py            # Pydantic models
│   ├── document_processor/
│   │   ├── __init__.py
│   │   ├── loader.py           # Multi-format document loaders
│   │   └── processor.py        # Document chunking
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── llm_client.py       # LLM provider interface
│   │   └── qa_engine.py        # Question-answering engine
│   └── storage/
│       ├── __init__.py
│       ├── vector_store.py     # Vector database management
│       └── document_store.py   # Document metadata storage
├── examples/
│   ├── simple_usage.py         # Basic usage example
│   ├── financial_analysis.py  # Financial document analysis
│   └── batch_upload.py         # Batch document processing
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── .env.example               # Environment configuration template
└── README.md                  # This file
```

## 🎯 Use Cases

### 1. Financial Document Analysis
Upload financial reports, spreadsheets, and statements to:
- Analyze revenue, expenses, and profit margins
- Compare financial periods
- Extract key metrics and trends
- Answer complex financial questions

### 2. Research and Knowledge Management
- Upload research papers, articles, and reports
- Build a searchable knowledge base
- Find specific information across multiple documents
- Generate summaries and insights

### 3. Legal Document Review
- Upload contracts, agreements, and legal documents
- Search for specific clauses or terms
- Compare documents
- Extract key information

### 4. Business Intelligence
- Process business reports and presentations
- Analyze market research data
- Extract insights from competitor analysis
- Answer strategic questions

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | LLM provider ('openai' or 'anthropic') | `openai` |
| `OPENAI_API_KEY` | OpenAI API key | - |
| `OPENAI_MODEL` | OpenAI model name | `gpt-4-turbo-preview` |
| `OPENAI_EMBEDDING_MODEL` | OpenAI embedding model | `text-embedding-3-small` |
| `ANTHROPIC_API_KEY` | Anthropic API key | - |
| `ANTHROPIC_MODEL` | Anthropic model name | `claude-3-opus-20240229` |
| `CHROMA_PERSIST_DIRECTORY` | ChromaDB storage path | `./chroma_db` |
| `UPLOAD_DIR` | Document upload directory | `./uploads` |
| `MAX_FILE_SIZE` | Max file size in MB | `50` |
| `CHUNK_SIZE` | Text chunk size | `1000` |
| `CHUNK_OVERLAP` | Chunk overlap size | `200` |
| `API_HOST` | API host | `0.0.0.0` |
| `API_PORT` | API port | `8000` |

### Supported File Types

| Format | Extensions | Description |
|--------|------------|-------------|
| PDF | `.pdf` | Portable Document Format |
| Word | `.docx`, `.doc` | Microsoft Word documents |
| Excel | `.xlsx`, `.xls` | Microsoft Excel spreadsheets |
| CSV | `.csv` | Comma-separated values |
| Text | `.txt` | Plain text files |

## 🔧 Advanced Features

### Custom Chunking Strategy
Modify chunking parameters in `.env`:
```env
CHUNK_SIZE=1500
CHUNK_OVERLAP=300
```

### Document Filtering
Query specific documents:
```python
response = requests.post(
    f"{BASE_URL}/ask",
    json={
        "question": "What is the summary?",
        "document_id": "specific-doc-id",
        "k": 5
    }
)
```

### Relevance Scores
Get relevance scores for sources:
```python
response = requests.post(
    f"{BASE_URL}/ask",
    json={
        "question": "What are the key points?",
        "include_scores": True
    }
)

for source in response.json()["sources"]:
    print(f"Relevance: {source['relevance_score']}")
```

## 🛠️ Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black src/
```

### Linting
```bash
flake8 src/
```

## 📊 Performance Considerations

- **Chunk Size**: Larger chunks provide more context but may reduce precision
- **Chunk Overlap**: Overlap ensures continuity but increases storage
- **k Parameter**: More chunks provide more context but increase LLM processing time
- **Embedding Model**: Affects search quality and speed
- **LLM Model**: GPT-4 is more accurate but slower than GPT-3.5

## 🔐 Security Notes

- Store API keys securely in `.env` file (never commit to version control)
- The `.env` file is included in `.gitignore` by default
- Uploaded documents are stored locally in the `uploads/` directory
- Vector embeddings are stored in `chroma_db/` directory
- Consider implementing authentication for production deployments

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Built with [LangChain](https://github.com/langchain-ai/langchain)
- Vector storage powered by [ChromaDB](https://www.trychroma.com/)
- API framework: [FastAPI](https://fastapi.tiangolo.com/)
- LLM providers: [OpenAI](https://openai.com/) and [Anthropic](https://anthropic.com/)

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with ❤️ for intelligent document processing**
