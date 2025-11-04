"""Document metadata storage and management."""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DocumentStore:
    """Manages document metadata and file storage."""

    def __init__(self, storage_path: str = "./uploads"):
        """Initialize document store."""
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.storage_path / "metadata.json"
        self.metadata = self._load_metadata()

    def _load_metadata(self) -> Dict[str, Any]:
        """Load metadata from file."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading metadata: {e}")
                return {"documents": {}}
        return {"documents": {}}

    def _save_metadata(self) -> None:
        """Save metadata to file."""
        try:
            with open(self.metadata_file, 'w') as f:
                json.dump(self.metadata, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving metadata: {e}")

    def add_document(
        self,
        document_id: str,
        file_path: str,
        file_name: str,
        file_type: str,
        chunk_count: int,
        **additional_metadata,
    ) -> None:
        """Add document metadata."""
        self.metadata["documents"][document_id] = {
            "document_id": document_id,
            "file_path": file_path,
            "file_name": file_name,
            "file_type": file_type,
            "chunk_count": chunk_count,
            "uploaded_at": datetime.utcnow().isoformat(),
            **additional_metadata,
        }
        self._save_metadata()
        logger.info(f"Added document metadata for {document_id}")

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get document metadata by ID."""
        return self.metadata["documents"].get(document_id)

    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Get all document metadata."""
        return list(self.metadata["documents"].values())

    def delete_document(self, document_id: str) -> bool:
        """Delete document metadata and file."""
        if document_id not in self.metadata["documents"]:
            return False

        doc_meta = self.metadata["documents"][document_id]
        file_path = Path(doc_meta["file_path"])

        # Delete file if it exists
        if file_path.exists():
            try:
                file_path.unlink()
                logger.info(f"Deleted file {file_path}")
            except Exception as e:
                logger.error(f"Error deleting file {file_path}: {e}")

        # Remove from metadata
        del self.metadata["documents"][document_id]
        self._save_metadata()
        logger.info(f"Deleted document metadata for {document_id}")
        return True

    def document_exists(self, document_id: str) -> bool:
        """Check if document exists."""
        return document_id in self.metadata["documents"]

    def get_document_count(self) -> int:
        """Get total number of documents."""
        return len(self.metadata["documents"])

    def clear(self) -> None:
        """Clear all document metadata."""
        # Delete all files
        for doc_meta in self.metadata["documents"].values():
            file_path = Path(doc_meta["file_path"])
            if file_path.exists():
                try:
                    file_path.unlink()
                except Exception as e:
                    logger.error(f"Error deleting file {file_path}: {e}")

        self.metadata = {"documents": {}}
        self._save_metadata()
        logger.info("Cleared document store")
