# 🚀 Sterling LLM - Quick Start Guide

## 1️⃣ Installation (5 minutes)

```bash
# Clone and navigate to the project
cd sterling_llm

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 2️⃣ Configuration (2 minutes)

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API key
# For OpenAI:
#   LLM_PROVIDER=openai
#   OPENAI_API_KEY=your-key-here
# For Anthropic:
#   LLM_PROVIDER=anthropic
#   ANTHROPIC_API_KEY=your-key-here
```

## 3️⃣ Start the Server (1 minute)

```bash
python main.py
```

The API will start at `http://localhost:8000`

## 4️⃣ Upload Documents & Ask Questions

### Option A: Using curl

```bash
# Upload a document
curl -X POST "http://localhost:8000/upload" \
  -F "file=@/path/to/your/document.pdf"

# Ask a question
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this document about?", "k": 5}'

# List all documents
curl "http://localhost:8000/documents"
```

### Option B: Using Python

```python
import requests

# Upload document
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/upload",
        files={"file": ("document.pdf", f)}
    )
    print(response.json())

# Ask question
response = requests.post(
    "http://localhost:8000/ask",
    json={"question": "What is the main topic?", "k": 5}
)
print(response.json()["answer"])
```

### Option C: Use Example Scripts

```bash
# Simple usage example
python examples/simple_usage.py

# Financial analysis
python examples/financial_analysis.py

# Batch upload
python examples/batch_upload.py
```

## 5️⃣ Common Use Cases

### Financial Document Analysis
```python
import requests

# Upload financial report
with open("q1_report.xlsx", "rb") as f:
    requests.post("http://localhost:8000/upload", files={"file": f})

# Ask financial questions
questions = [
    "What is the total revenue?",
    "What are the main expenses?",
    "What is the profit margin?",
]

for q in questions:
    response = requests.post(
        "http://localhost:8000/ask",
        json={"question": q}
    )
    print(f"Q: {q}")
    print(f"A: {response.json()['answer']}\n")
```

### Research Document Analysis
```python
# Upload multiple research papers
papers = ["paper1.pdf", "paper2.pdf", "paper3.pdf"]
for paper in papers:
    with open(paper, "rb") as f:
        requests.post("http://localhost:8000/upload", files={"file": f})

# Ask across all papers
response = requests.post(
    "http://localhost:8000/ask",
    json={
        "question": "What are the common findings across all papers?",
        "k": 10
    }
)
print(response.json()["answer"])
```

## 🎯 Next Steps

1. **Read the full README.md** for advanced features
2. **Check out the examples/** directory for more use cases
3. **Customize chunk size and overlap** in `.env` for your use case
4. **Try different LLM models** for better results

## 🆘 Troubleshooting

### API won't start
- Check Python version: `python --version` (needs 3.9+)
- Check if port 8000 is in use: `lsof -i :8000`
- Check `.env` file exists and has valid API key

### Upload fails
- Check file format is supported (PDF, DOCX, CSV, XLSX, TXT)
- Check file size < 50MB (configurable in `.env`)
- Check file is not corrupted

### No answer / Poor answers
- Ensure documents are uploaded successfully
- Try increasing `k` parameter (number of chunks)
- Check if your question is related to document content
- Try adjusting `CHUNK_SIZE` in `.env`

### Out of API credits
- Check your OpenAI/Anthropic account balance
- Consider using local embeddings (automatic fallback)

## 📖 Documentation

- **Full Documentation**: README.md
- **API Reference**: http://localhost:8000/docs (when server is running)
- **Examples**: See `examples/` directory

---

**You're ready to go! Start uploading documents and asking questions! 🎉**
