"""Simple usage example for Sterling LLM."""

import requests
import json
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000"


def upload_document(file_path: str):
    """Upload a document to Sterling LLM."""
    print(f"\n📤 Uploading document: {file_path}")

    with open(file_path, "rb") as f:
        files = {"file": (Path(file_path).name, f)}
        response = requests.post(f"{BASE_URL}/upload", files=files)

    if response.status_code == 200:
        data = response.json()
        print(f"✅ Upload successful!")
        print(f"   Document ID: {data['document_id']}")
        print(f"   File name: {data['file_name']}")
        print(f"   File type: {data['file_type']}")
        print(f"   Chunks created: {data['chunk_count']}")
        return data["document_id"]
    else:
        print(f"❌ Upload failed: {response.text}")
        return None


def list_documents():
    """List all uploaded documents."""
    print("\n📚 Listing all documents...")

    response = requests.get(f"{BASE_URL}/documents")

    if response.status_code == 200:
        data = response.json()
        print(f"✅ Total documents: {data['total_documents']}")
        for doc in data["documents"]:
            print(f"\n   📄 {doc['file_name']}")
            print(f"      ID: {doc['document_id']}")
            print(f"      Type: {doc['file_type']}")
            print(f"      Chunks: {doc['chunk_count']}")
            print(f"      Uploaded: {doc['uploaded_at']}")
    else:
        print(f"❌ Failed to list documents: {response.text}")


def ask_question(question: str, document_id: str = None, include_scores: bool = False):
    """Ask a question to Sterling LLM."""
    print(f"\n❓ Question: {question}")

    payload = {
        "question": question,
        "k": 5,
        "include_scores": include_scores,
    }

    if document_id:
        payload["document_id"] = document_id

    response = requests.post(f"{BASE_URL}/ask", json=payload)

    if response.status_code == 200:
        data = response.json()
        print(f"\n💡 Answer: {data['answer']}")
        print(f"\n📖 Sources ({len(data['sources'])} chunks):")
        for i, source in enumerate(data["sources"], 1):
            print(f"\n   Source {i}:")
            print(f"   {source['content'][:150]}...")
            if include_scores and "relevance_score" in source:
                print(f"   Relevance: {source['relevance_score']:.4f}")
            print(f"   Metadata: {json.dumps(source['metadata'], indent=2)}")
    else:
        print(f"❌ Failed to get answer: {response.text}")


def delete_document(document_id: str):
    """Delete a document."""
    print(f"\n🗑️  Deleting document: {document_id}")

    response = requests.delete(f"{BASE_URL}/documents/{document_id}")

    if response.status_code == 200:
        data = response.json()
        print(f"✅ {data['message']}")
    else:
        print(f"❌ Failed to delete document: {response.text}")


def main():
    """Main example workflow."""
    print("=" * 60)
    print("🚀 Sterling LLM - Simple Usage Example")
    print("=" * 60)

    # Check if API is running
    try:
        response = requests.get(BASE_URL)
        print(f"\n✅ API is running (version: {response.json()['version']})")
    except Exception as e:
        print(f"\n❌ Cannot connect to API at {BASE_URL}")
        print(f"   Make sure the server is running: python main.py")
        return

    # Example workflow
    print("\n" + "=" * 60)
    print("Example Workflow:")
    print("=" * 60)

    # 1. Upload a document (you'll need to provide an actual file path)
    print("\n1️⃣  Upload Document")
    print("   Note: Update the file path below with your actual document")
    # document_id = upload_document("path/to/your/document.pdf")

    # 2. List documents
    print("\n2️⃣  List Documents")
    list_documents()

    # 3. Ask questions (uncomment after uploading documents)
    print("\n3️⃣  Ask Questions")
    print("   Note: Uncomment after uploading documents")
    # ask_question("What is the main topic of the document?")
    # ask_question("What are the key findings?", include_scores=True)

    # 4. Delete a document (uncomment to test)
    print("\n4️⃣  Delete Document")
    print("   Note: Uncomment to test deletion")
    # delete_document(document_id)

    print("\n" + "=" * 60)
    print("📝 To use this example:")
    print("   1. Start the API server: python main.py")
    print("   2. Update the file path in upload_document()")
    print("   3. Uncomment the example calls")
    print("   4. Run this script: python examples/simple_usage.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
