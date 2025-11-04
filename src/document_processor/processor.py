"""Document processing and chunking."""

from typing import List
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from ..config import settings


class DocumentProcessor:
    """Processes and chunks documents for storage."""

    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """Initialize processor with chunking parameters."""
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def process_documents(self, documents: List[Document]) -> List[Document]:
        """Process and chunk documents."""
        # Split documents into chunks
        chunks = self.text_splitter.split_documents(documents)

        # Add chunk metadata
        for i, chunk in enumerate(chunks):
            chunk.metadata["chunk_id"] = i
            chunk.metadata["total_chunks"] = len(chunks)

        return chunks

    def process_text(self, text: str, metadata: dict = None) -> List[Document]:
        """Process raw text into chunks."""
        chunks = self.text_splitter.split_text(text)

        documents = []
        for i, chunk in enumerate(chunks):
            doc_metadata = metadata.copy() if metadata else {}
            doc_metadata.update({
                "chunk_id": i,
                "total_chunks": len(chunks),
            })
            documents.append(Document(page_content=chunk, metadata=doc_metadata))

        return documents
