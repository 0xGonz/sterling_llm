"""Example: Batch upload multiple documents."""

import requests
from pathlib import Path
from typing import List

BASE_URL = "http://localhost:8000"


def batch_upload_documents(directory: str, extensions: List[str] = None):
    """
    Upload all documents from a directory.

    Args:
        directory: Path to directory containing documents
        extensions: List of file extensions to include (e.g., ['.pdf', '.xlsx'])
    """
    if extensions is None:
        extensions = [".pdf", ".docx", ".csv", ".xlsx", ".txt"]

    directory_path = Path(directory)

    if not directory_path.exists():
        print(f"❌ Directory not found: {directory}")
        return []

    # Find all matching files
    files_to_upload = []
    for ext in extensions:
        files_to_upload.extend(directory_path.glob(f"*{ext}"))
        files_to_upload.extend(directory_path.glob(f"*{ext.upper()}"))

    if not files_to_upload:
        print(f"❌ No matching files found in {directory}")
        return []

    print(f"\n{'='*60}")
    print(f"📦 Batch Upload: {len(files_to_upload)} files found")
    print(f"{'='*60}")

    uploaded_docs = []
    failed_uploads = []

    for i, file_path in enumerate(files_to_upload, 1):
        print(f"\n[{i}/{len(files_to_upload)}] Uploading: {file_path.name}")

        try:
            with open(file_path, "rb") as f:
                files = {"file": (file_path.name, f)}
                response = requests.post(f"{BASE_URL}/upload", files=files)

            if response.status_code == 200:
                data = response.json()
                uploaded_docs.append(data)
                print(f"   ✅ Success - {data['chunk_count']} chunks")
            else:
                failed_uploads.append((file_path.name, response.text))
                print(f"   ❌ Failed: {response.text}")

        except Exception as e:
            failed_uploads.append((file_path.name, str(e)))
            print(f"   ❌ Error: {e}")

    # Summary
    print(f"\n{'='*60}")
    print(f"📊 Upload Summary")
    print(f"{'='*60}")
    print(f"✅ Successful: {len(uploaded_docs)}")
    print(f"❌ Failed: {len(failed_uploads)}")

    if uploaded_docs:
        print(f"\n📄 Uploaded Documents:")
        for doc in uploaded_docs:
            print(f"   • {doc['file_name']} ({doc['file_type']}) - {doc['chunk_count']} chunks")

    if failed_uploads:
        print(f"\n❌ Failed Uploads:")
        for filename, error in failed_uploads:
            print(f"   • {filename}: {error}")

    return uploaded_docs


def ask_across_all_documents(question: str):
    """Ask a question that searches across all uploaded documents."""
    print(f"\n{'='*60}")
    print(f"❓ Searching across all documents")
    print(f"{'='*60}")
    print(f"Question: {question}\n")

    response = requests.post(
        f"{BASE_URL}/ask",
        json={
            "question": question,
            "k": 10,  # Search more chunks since we have multiple docs
            "include_scores": True,
        },
    )

    if response.status_code == 200:
        data = response.json()
        print(f"💡 Answer:\n{data['answer']}\n")

        print(f"📖 Sources from uploaded documents:")
        for i, source in enumerate(data["sources"], 1):
            metadata = source["metadata"]
            print(f"\n   Source {i}:")
            print(f"   Document: {metadata.get('source', 'Unknown')}")
            print(f"   Relevance: {source.get('relevance_score', 'N/A')}")
            print(f"   Content: {source['content'][:150]}...")
    else:
        print(f"❌ Failed: {response.text}")


if __name__ == "__main__":
    print("📦 Batch Upload Example")
    print("\nThis script uploads all supported documents from a directory.")
    print("\nTo use:")
    print("1. Start the API: python main.py")
    print("2. Update the directory path below")
    print("3. Run: python examples/batch_upload.py")

    # Example usage (uncomment and update path):
    # uploaded = batch_upload_documents("path/to/your/documents")
    #
    # if uploaded:
    #     # Ask questions across all uploaded documents
    #     ask_across_all_documents("What are the common themes across all documents?")
    #     ask_across_all_documents("Summarize the key financial metrics")
    #     ask_across_all_documents("What are the main risks mentioned?")
