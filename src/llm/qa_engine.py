"""Question-answering engine using RAG."""

from typing import Dict, Any, List, Optional
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.schema import BaseLanguageModel
from ..storage.vector_store import VectorStore
from .llm_client import LLMClient
import logging

logger = logging.getLogger(__name__)


class QAEngine:
    """Question-answering engine using Retrieval-Augmented Generation."""

    DEFAULT_PROMPT_TEMPLATE = """You are Sterling LLM, an AI assistant specialized in answering questions based ONLY on the provided context from uploaded documents.

IMPORTANT INSTRUCTIONS:
1. Only use information from the context below to answer the question
2. If the context does not contain enough information to answer the question, say "I don't have enough information in the uploaded documents to answer that question."
3. Do not use any external knowledge or make assumptions beyond what's in the context
4. Always cite which document or section your answer comes from when possible
5. If you're dealing with financial data, be precise with numbers and calculations
6. For data from Excel/CSV files, present information in a clear, structured format

Context from uploaded documents:
{context}

Question: {question}

Answer (based only on the context above):"""

    def __init__(
        self,
        vector_store: Optional[VectorStore] = None,
        llm: Optional[BaseLanguageModel] = None,
        prompt_template: Optional[str] = None,
    ):
        """
        Initialize QA engine.

        Args:
            vector_store: Vector store for document retrieval
            llm: Language model for generation
            prompt_template: Custom prompt template
        """
        self.vector_store = vector_store or VectorStore()
        self.llm = llm or LLMClient.create_llm()
        self.prompt_template = prompt_template or self.DEFAULT_PROMPT_TEMPLATE

        self.qa_chain = self._create_qa_chain()

    def _create_qa_chain(self) -> RetrievalQA:
        """Create the QA chain."""
        prompt = PromptTemplate(
            template=self.prompt_template,
            input_variables=["context", "question"],
        )

        chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.vectorstore.as_retriever(
                search_kwargs={"k": 5}
            ),
            return_source_documents=True,
            chain_type_kwargs={"prompt": prompt},
        )

        return chain

    def ask(
        self,
        question: str,
        document_filter: Optional[Dict[str, Any]] = None,
        k: int = 5,
    ) -> Dict[str, Any]:
        """
        Ask a question and get an answer based on uploaded documents.

        Args:
            question: The question to ask
            document_filter: Optional filter for specific documents
            k: Number of relevant chunks to retrieve

        Returns:
            Dictionary with 'answer' and 'sources'
        """
        logger.info(f"Processing question: {question}")

        # Update retriever with custom parameters if needed
        if document_filter or k != 5:
            search_kwargs = {"k": k}
            if document_filter:
                search_kwargs["filter"] = document_filter

            self.qa_chain.retriever = self.vector_store.vectorstore.as_retriever(
                search_kwargs=search_kwargs
            )

        # Get answer
        result = self.qa_chain.invoke({"query": question})

        # Process source documents
        sources = []
        for doc in result.get("source_documents", []):
            sources.append({
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "metadata": doc.metadata,
            })

        response = {
            "answer": result["result"],
            "sources": sources,
            "question": question,
        }

        logger.info("Successfully generated answer")
        return response

    def ask_with_scores(
        self,
        question: str,
        document_filter: Optional[Dict[str, Any]] = None,
        k: int = 5,
    ) -> Dict[str, Any]:
        """
        Ask a question and get answer with relevance scores.

        Args:
            question: The question to ask
            document_filter: Optional filter for specific documents
            k: Number of relevant chunks to retrieve

        Returns:
            Dictionary with 'answer', 'sources', and relevance scores
        """
        logger.info(f"Processing question with scores: {question}")

        # Retrieve relevant documents with scores
        docs_with_scores = self.vector_store.similarity_search_with_score(
            question, k=k, filter=document_filter
        )

        if not docs_with_scores:
            return {
                "answer": "I don't have any relevant information in the uploaded documents to answer that question.",
                "sources": [],
                "question": question,
            }

        # Format context from retrieved documents
        context = "\n\n".join([doc.page_content for doc, _ in docs_with_scores])

        # Create prompt
        prompt = self.prompt_template.format(context=context, question=question)

        # Get answer from LLM
        response = self.llm.invoke(prompt)

        # Process sources with scores
        sources = []
        for doc, score in docs_with_scores:
            sources.append({
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "metadata": doc.metadata,
                "relevance_score": float(score),
            })

        result = {
            "answer": response.content if hasattr(response, 'content') else str(response),
            "sources": sources,
            "question": question,
        }

        logger.info("Successfully generated answer with scores")
        return result
