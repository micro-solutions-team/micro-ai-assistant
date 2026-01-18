from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
import os
from dotenv import load_dotenv
import logging

from .ingest import get_vector_store

load_dotenv()
logger = logging.getLogger(__name__)

# Initialize LLM
llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    temperature=0.1,
    groq_api_key=os.getenv("GROQ_API_KEY")
)

# Custom prompt template
PROMPT_TEMPLATE = """You are a helpful corporate AI assistant with access to company documents and manuals. 
Your role is to provide accurate, professional answers based on the provided context.

Use the following pieces of context to answer the question at the end. 
If you don't know the answer based on the context, just say that you don't have enough information in the documents to answer this question. Don't make up an answer.

Always cite the source document when providing information.

Context:
{context}

Question: {question}

Provide a clear, professional answer:"""

prompt = PromptTemplate(
    template=PROMPT_TEMPLATE,
    input_variables=["context", "question"]
)

def format_docs(docs):
    """Format documents for context"""
    return "\n\n".join([
        f"Source: {doc.metadata.get('source_file', 'Unknown')}\n{doc.page_content}" 
        for doc in docs
    ])

def query_assistant(question: str, k: int = 4) -> dict:
    """
    Query the RAG assistant with a question
    
    Args:
        question: User's question
        k: Number of relevant chunks to retrieve
        
    Returns:
        dict with answer and sources
    """
    try:
        logger.info(f"Processing question: {question}")
        
        # Get vector store and create retriever
        vectorstore = get_vector_store()
        retriever = vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )
        
        # Create RAG chain
        rag_chain = (
            {
                "context": retriever | format_docs,
                "question": RunnablePassthrough()
            }
            | prompt
            | llm
            | StrOutputParser()
        )
        
        # Get relevant documents
        relevant_docs = retriever.invoke(question)

        
        # Generate answer
        answer = rag_chain.invoke(question)
        
        # Format sources
        sources = [
            {
                "source_file": doc.metadata.get("source_file", "Unknown"),
                "page": doc.metadata.get("page", "N/A"),
                "chunk_index": doc.metadata.get("chunk_index", 0),
                "content_preview": doc.page_content[:200] + "..."
            }
            for doc in relevant_docs
        ]
        
        logger.info(f"Generated answer with {len(sources)} sources")
        
        return {
            "answer": answer,
            "sources": sources,
            "num_sources": len(sources)
        }
    
    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        raise Exception(f"Failed to process query: {str(e)}")

def get_collection_stats():
    """
    Get statistics about the vector store collection
    """
    try:
        vectorstore = get_vector_store()
        collection = vectorstore._collection
        return {
            "count": collection.count(),
            "name": collection.name
        }
    except Exception as e:
        logger.error(f"Stats error: {str(e)}")
        return {"count": 0, "error": str(e)}