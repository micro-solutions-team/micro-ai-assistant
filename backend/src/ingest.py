from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# Configuration
CHROMA_PATH = "data/chroma_db"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

def get_embeddings():
    """
    Initialize and return HuggingFace embeddings
    """
    return HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )

def get_vector_store():
    """
    Get or create Chroma vector store
    """
    embeddings = get_embeddings()
    return Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings,
        collection_name="corporate_documents"
    )

def ingest_document(file_path: str) -> int:
    """
    Ingest a PDF document into the vector database
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Number of chunks created
    """
    try:
        logger.info(f"Starting ingestion of: {file_path}")
        
        # Load PDF
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        
        logger.info(f"Loaded {len(documents)} pages")
        
        # Split into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        
        chunks = text_splitter.split_documents(documents)
        
        # Add metadata
        for i, chunk in enumerate(chunks):
            chunk.metadata.update({
                "source_file": Path(file_path).name,
                "chunk_index": i,
                "total_chunks": len(chunks)
            })
        
        logger.info(f"Created {len(chunks)} chunks")
        
        # Store in Chroma
        vectorstore = get_vector_store()
        vectorstore.add_documents(chunks)
        
        logger.info(f"Successfully ingested {len(chunks)} chunks into ChromaDB")
        
        return len(chunks)
    
    except Exception as e:
        logger.error(f"Ingestion error: {str(e)}")
        raise Exception(f"Failed to ingest document: {str(e)}")

def clear_vector_store():
    """
    Clear all documents from the vector store (useful for testing)
    """
    try:
        vectorstore = get_vector_store()
        vectorstore.delete_collection()
        logger.info("Vector store cleared")
    except Exception as e:
        logger.error(f"Error clearing vector store: {str(e)}")