"""Document loaders for various file formats."""

from pathlib import Path
from typing import List, Dict, Any
import pandas as pd
from langchain.docstore.document import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    CSVLoader,
    UnstructuredExcelLoader,
    TextLoader,
)


class DocumentLoader:
    """Handles loading documents from various file formats."""

    SUPPORTED_EXTENSIONS = {
        '.pdf': 'pdf',
        '.docx': 'docx',
        '.doc': 'docx',
        '.csv': 'csv',
        '.xlsx': 'excel',
        '.xls': 'excel',
        '.txt': 'text',
    }

    @classmethod
    def is_supported(cls, file_path: str) -> bool:
        """Check if file type is supported."""
        ext = Path(file_path).suffix.lower()
        return ext in cls.SUPPORTED_EXTENSIONS

    @classmethod
    def get_file_type(cls, file_path: str) -> str:
        """Get the file type from extension."""
        ext = Path(file_path).suffix.lower()
        return cls.SUPPORTED_EXTENSIONS.get(ext, 'unknown')

    @classmethod
    def load_pdf(cls, file_path: str) -> List[Document]:
        """Load PDF file."""
        loader = PyPDFLoader(file_path)
        return loader.load()

    @classmethod
    def load_docx(cls, file_path: str) -> List[Document]:
        """Load Word document."""
        loader = Docx2txtLoader(file_path)
        return loader.load()

    @classmethod
    def load_csv(cls, file_path: str) -> List[Document]:
        """Load CSV file."""
        try:
            # Use pandas for better handling of CSV files
            df = pd.read_csv(file_path)

            # Convert DataFrame to text representation
            content = f"CSV Data from {Path(file_path).name}\n\n"
            content += f"Columns: {', '.join(df.columns.tolist())}\n\n"
            content += f"Number of rows: {len(df)}\n\n"

            # Add summary statistics for numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                content += "Numeric Column Statistics:\n"
                content += df[numeric_cols].describe().to_string() + "\n\n"

            # Add the actual data
            content += "Data:\n"
            content += df.to_string(index=False)

            metadata = {
                "source": file_path,
                "file_type": "csv",
                "columns": df.columns.tolist(),
                "row_count": len(df),
            }

            return [Document(page_content=content, metadata=metadata)]
        except Exception as e:
            # Fallback to CSVLoader if pandas fails
            loader = CSVLoader(file_path)
            return loader.load()

    @classmethod
    def load_excel(cls, file_path: str) -> List[Document]:
        """Load Excel file."""
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            documents = []

            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)

                content = f"Excel Sheet: {sheet_name} from {Path(file_path).name}\n\n"
                content += f"Columns: {', '.join(df.columns.tolist())}\n\n"
                content += f"Number of rows: {len(df)}\n\n"

                # Add summary statistics for numeric columns
                numeric_cols = df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    content += "Numeric Column Statistics:\n"
                    content += df[numeric_cols].describe().to_string() + "\n\n"

                # Add the actual data
                content += "Data:\n"
                content += df.to_string(index=False)

                metadata = {
                    "source": file_path,
                    "file_type": "excel",
                    "sheet_name": sheet_name,
                    "columns": df.columns.tolist(),
                    "row_count": len(df),
                }

                documents.append(Document(page_content=content, metadata=metadata))

            return documents
        except Exception as e:
            # Fallback to UnstructuredExcelLoader
            loader = UnstructuredExcelLoader(file_path)
            return loader.load()

    @classmethod
    def load_text(cls, file_path: str) -> List[Document]:
        """Load text file."""
        loader = TextLoader(file_path)
        return loader.load()

    @classmethod
    def load(cls, file_path: str) -> List[Document]:
        """Load document based on file type."""
        if not cls.is_supported(file_path):
            raise ValueError(f"Unsupported file type: {Path(file_path).suffix}")

        file_type = cls.get_file_type(file_path)

        loaders = {
            'pdf': cls.load_pdf,
            'docx': cls.load_docx,
            'csv': cls.load_csv,
            'excel': cls.load_excel,
            'text': cls.load_text,
        }

        loader_func = loaders.get(file_type)
        if not loader_func:
            raise ValueError(f"No loader found for file type: {file_type}")

        return loader_func(file_path)
