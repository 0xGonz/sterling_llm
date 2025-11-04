"""Example: Financial document analysis with Sterling LLM."""

import requests
from pathlib import Path

BASE_URL = "http://localhost:8000"


def analyze_financial_document(file_path: str):
    """
    Upload and analyze a financial document.

    Works with Excel spreadsheets, CSV files, or PDF financial reports.
    """
    print(f"\n{'='*60}")
    print(f"📊 Financial Document Analysis")
    print(f"{'='*60}")

    # Upload the financial document
    print(f"\n📤 Uploading: {Path(file_path).name}")

    with open(file_path, "rb") as f:
        files = {"file": (Path(file_path).name, f)}
        response = requests.post(f"{BASE_URL}/upload", files=files)

    if response.status_code != 200:
        print(f"❌ Upload failed: {response.text}")
        return

    doc_data = response.json()
    document_id = doc_data["document_id"]

    print(f"✅ Document uploaded successfully!")
    print(f"   Document ID: {document_id}")
    print(f"   Chunks: {doc_data['chunk_count']}")

    # Financial analysis questions
    financial_questions = [
        "What is the total revenue?",
        "What are the main expense categories?",
        "What is the profit margin?",
        "Show me the year-over-year growth",
        "What are the key financial metrics?",
        "What is the cash flow situation?",
        "Are there any notable trends in the data?",
        "What are the top 5 line items by value?",
    ]

    print(f"\n{'='*60}")
    print("🔍 Analyzing Financial Data")
    print(f"{'='*60}")

    for i, question in enumerate(financial_questions, 1):
        print(f"\n{'─'*60}")
        print(f"Question {i}: {question}")
        print(f"{'─'*60}")

        response = requests.post(
            f"{BASE_URL}/ask",
            json={
                "question": question,
                "document_id": document_id,
                "k": 3,
                "include_scores": True,
            },
        )

        if response.status_code == 200:
            data = response.json()
            print(f"\n💡 Answer:\n{data['answer']}")

            # Show top source
            if data["sources"]:
                source = data["sources"][0]
                print(f"\n📌 Primary Source:")
                print(f"   {source['content'][:200]}...")
                if "relevance_score" in source:
                    print(f"   Relevance: {source['relevance_score']:.4f}")
        else:
            print(f"❌ Failed: {response.text}")

        print()

    print(f"\n{'='*60}")
    print("✅ Financial Analysis Complete")
    print(f"{'='*60}")

    return document_id


def compare_financial_periods(file1: str, file2: str):
    """Compare financial data from two different periods."""
    print(f"\n{'='*60}")
    print(f"📊 Financial Period Comparison")
    print(f"{'='*60}")

    # Upload both documents
    doc_ids = []
    for file_path in [file1, file2]:
        with open(file_path, "rb") as f:
            files = {"file": (Path(file_path).name, f)}
            response = requests.post(f"{BASE_URL}/upload", files=files)

            if response.status_code == 200:
                doc_id = response.json()["document_id"]
                doc_ids.append(doc_id)
                print(f"✅ Uploaded: {Path(file_path).name} (ID: {doc_id})")
            else:
                print(f"❌ Failed to upload: {file_path}")
                return

    # Comparison questions (asked across all documents)
    comparison_questions = [
        "Compare the revenue between the two periods",
        "What are the major changes in expenses?",
        "How has the profit margin changed?",
        "What trends do you see across the periods?",
    ]

    print(f"\n{'='*60}")
    print("🔍 Comparing Periods")
    print(f"{'='*60}")

    for question in comparison_questions:
        print(f"\n❓ {question}")

        response = requests.post(
            f"{BASE_URL}/ask",
            json={"question": question, "k": 5},
        )

        if response.status_code == 200:
            data = response.json()
            print(f"\n💡 {data['answer']}\n")

    return doc_ids


if __name__ == "__main__":
    print("📊 Financial Analysis Example")
    print("\nThis script demonstrates how to use Sterling LLM for financial analysis.")
    print("\nTo use:")
    print("1. Start the API: python main.py")
    print("2. Update file paths below with your financial documents")
    print("3. Run: python examples/financial_analysis.py")

    # Example usage (uncomment and update paths):
    # analyze_financial_document("path/to/financial_report.xlsx")
    # compare_financial_periods("path/to/q1_2024.xlsx", "path/to/q2_2024.xlsx")
