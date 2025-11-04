"""Vector store for document embeddings and retrieval."""

from typing import List, Dict, Any, Optional
from langchain.docstore.document import Document
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from ..config import settings
import logging

logger = logging.getLogger(__name__)


class VectorStore:
    """Manages vector storage and retrieval using ChromaDB."""

    def __init__(self, collection_name: str = "sterling_documents"):
        """Initialize vector store."""
        self.collection_name = collection_name
        self.embeddings = self._initialize_embeddings()
        self.vectorstore = self._initialize_vectorstore()

    def _initialize_embeddings(self):
        """Initialize embedding model based on configuration."""
        if settings.llm_provider == "openai" and settings.openai_api_key:
            logger.info("Using OpenAI embeddings")
            return OpenAIEmbeddings(
                openai_api_key=settings.openai_api_key,
                model=settings.openai_embedding_model,
            )
        else:
            # Fallback to local HuggingFace embeddings
            logger.info("Using HuggingFace embeddings (local)")
            return HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )

    def _initialize_vectorstore(self):
        """Initialize ChromaDB vector store."""
        persist_directory = str(settings.get_chroma_path())

        return Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=persist_directory,
        )

    def add_documents(
        self, documents: List[Document], document_id: Optional[str] = None
    ) -> List[str]:
        """
        Add documents to vector store.

        Args:
            documents: List of documents to add
            document_id: Optional document ID to associate with all chunks

        Returns:
            List of IDs for added documents
        """
        # Add document_id to metadata if provided
        if document_id:
            for doc in documents:
                doc.metadata["document_id"] = document_id

        ids = self.vectorstore.add_documents(documents)
        logger.info(f"Added {len(documents)} chunks to vector store")
        return ids

    def similarity_search(
        self, query: str, k: int = 5, filter: Optional[Dict[str, Any]] = None
    ) -> List[Document]:
        """
        Search for similar documents.

        Args:
            query: Query text
            k: Number of results to return
            filter: Optional metadata filter

        Returns:
            List of relevant documents
        """
        return self.vectorstore.similarity_search(query, k=k, filter=filter)

    def similarity_search_with_score(
        self, query: str, k: int = 5, filter: Optional[Dict[str, Any]] = None
    ) -> List[tuple[Document, float]]:
        """
        Search for similar documents with relevance scores.

        Args:
            query: Query text
            k: Number of results to return
            filter: Optional metadata filter

        Returns:
            List of (document, score) tuples
        """
        return self.vectorstore.similarity_search_with_score(query, k=k, filter=filter)

    def delete_by_document_id(self, document_id: str) -> None:
        """Delete all chunks associated with a document ID."""
        # ChromaDB delete by filter
        self.vectorstore.delete(where={"document_id": document_id})
        logger.info(f"Deleted document {document_id} from vector store")

    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Get metadata for all documents in the store."""
        try:
            collection = self.vectorstore._collection
            results = collection.get()

            # Extract unique document IDs and metadata
            documents = {}
            for metadata in results.get("metadatas", []):
                doc_id = metadata.get("document_id")
                if doc_id and doc_id not in documents:
                    documents[doc_id] = metadata

            return list(documents.values())
        except Exception as e:
            logger.error(f"Error getting all documents: {e}")
            return []

    def clear(self) -> None:
        """Clear all documents from the vector store."""
        try:
            self.vectorstore.delete_collection()
            self.vectorstore = self._initialize_vectorstore()
            logger.info("Cleared vector store")
        except Exception as e:
            logger.error(f"Error clearing vector store: {e}")
