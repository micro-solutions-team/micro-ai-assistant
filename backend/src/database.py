from pymongo import MongoClient
from datetime import datetime
import os
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

# MongoDB configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://admin:password@localhost:27017")
DB_NAME = os.getenv("DB_NAME", "corporate_ai")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "query_logs")

def get_mongo_client():
    """
    Get MongoDB client connection
    """
    try:
        client = MongoClient(MONGO_URI)
        # Test connection
        client.admin.command('ping')
        logger.info("MongoDB connection successful")
        return client
    except Exception as e:
        logger.error(f"MongoDB connection error: {str(e)}")
        raise Exception(f"Failed to connect to MongoDB: {str(e)}")

def get_collection():
    """
    Get the MongoDB collection for query logs
    """
    client = get_mongo_client()
    db = client[DB_NAME]
    return db[COLLECTION_NAME]

def log_query_to_mongo(question: str, answer: str, sources: list, session_id: str = "default"):
    """
    Log a query and its answer to MongoDB
    
    Args:
        question: User's question
        answer: AI's answer
        sources: List of source documents used
        session_id: Session identifier
    """
    try:
        collection = get_collection()
        
        log_entry = {
            "timestamp": datetime.utcnow(),
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "sources": sources,
            "num_sources": len(sources),
            "metadata": {
                "llm_model": "llama-3.3-70b-versatile",
                "embedding_model": "all-MiniLM-L6-v2",
                "vector_db": "chroma"
            }
        }
        
        result = collection.insert_one(log_entry)
        logger.info(f"Query logged to MongoDB with ID: {result.inserted_id}")
        
        return str(result.inserted_id)
    
    except Exception as e:
        logger.error(f"MongoDB logging error: {str(e)}")
        # Don't raise - logging failure shouldn't break the query
        return None

def get_query_history(limit: int = 10, session_id: str = None):
    """
    Retrieve query history from MongoDB
    
    Args:
        limit: Maximum number of records to return
        session_id: Filter by session ID (optional)
        
    Returns:
        List of query log entries
    """
    try:
        collection = get_collection()
        
        query = {}
        if session_id:
            query["session_id"] = session_id
        
        cursor = collection.find(query).sort("timestamp", -1).limit(limit)
        
        history = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])  # Convert ObjectId to string
            doc["timestamp"] = doc["timestamp"].isoformat()
            history.append(doc)
        
        logger.info(f"Retrieved {len(history)} query logs")
        return history
    
    except Exception as e:
        logger.error(f"Error retrieving history: {str(e)}")
        return []

def get_analytics():
    """
    Get analytics from query logs
    """
    try:
        collection = get_collection()
        
        total_queries = collection.count_documents({})
        
        # Get most recent queries
        recent = list(collection.find().sort("timestamp", -1).limit(5))
        
        # Get unique sessions
        unique_sessions = collection.distinct("session_id")
        
        return {
            "total_queries": total_queries,
            "unique_sessions": len(unique_sessions),
            "recent_queries": [
                {
                    "question": q["question"],
                    "timestamp": q["timestamp"].isoformat()
                }
                for q in recent
            ]
        }
    
    except Exception as e:
        logger.error(f"Analytics error: {str(e)}")
        return {"error": str(e)}