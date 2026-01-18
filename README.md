# Corporate AI Assistant - Document Intelligence Platform

> **Enterprise-grade RAG (Retrieval Augmented Generation) system for intelligent document processing and query answering.**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-19.2-blue.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 Overview

The Corporate AI Assistant is a production-ready document intelligence platform that enables organizations to:
- 📄 **Upload and process** PDF documents with advanced text extraction
- 🔍 **Query documents** using natural language processing
- 💬 **Receive accurate answers** with source citations
- 📊 **Track usage** with MongoDB logging and analytics
- 🚀 **Scale efficiently** with vector database technology

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   React UI  │ ───> │  FastAPI     │ ───> │  ChromaDB   │
│   (Vite)    │      │  Backend     │      │  (Vectors)  │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │   MongoDB    │
                     │   (Logs)     │
                     └──────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │   Groq LLM   │
                     │  (llama-3.3) │
                     └──────────────┘
```

## ✨ Features

### 🎯 Core Capabilities
- **PDF Processing**: Automatic chunking and vectorization with HuggingFace embeddings
- **Semantic Search**: ChromaDB-powered similarity search for context retrieval
- **LLM Integration**: Groq's llama-3.3-70b-versatile for response generation
- **Source Citations**: Automatic source tracking and reference linking
- **Query Logging**: Complete audit trail in MongoDB

### 🎨 Modern UI
- Mobile-first responsive design
- Real-time chat interface
- Beautiful glassmorphism effects
- File upload with progress tracking
- Source citation display

## Frontend Screenshots

### Dashboard
![Frontend Main UI](showcase/2.jpg)

### Upload Page
![Interaction with LLM after Uploading a PDF file](showcase/1.jpg)

### 🔧 Technical Stack

**Backend:**
- FastAPI (Python 3.9+)
- LangChain for RAG orchestration
- ChromaDB for vector storage
- MongoDB for logging
- Groq LLM API

**Frontend:**
- React 19.2
- Vite 7.2
- Tailwind CSS v4
- Lucide Icons

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Node.js 20.19 or higher
- Docker Desktop (for MongoDB)
- Groq API key ([Get one here](https://console.groq.com))

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/corporate-ai-assistant.git
cd corporate-ai-assistant
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install
```

### 4. Start MongoDB
```bash
# From project root
docker-compose up -d
```

### 5. Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn src.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Access the app:** Open http://localhost:5173

## 📁 Project Structure

```
corporate-ai-assistant/
├── backend/
│   ├── src/
│   │   ├── main.py           # FastAPI application
│   │   ├── ingest.py         # Document processing
│   │   ├── assistant.py      # RAG logic
│   │   ├── database.py       # MongoDB integration
│   │   
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main React component
│   │   ├── main.jsx          # Entry point
│   │   └── index.css         # Tailwind styles
│   ├── package.json
│   └── vite.config.js
├── data/
│   ├── uploads/              # PDF storage
│   └── chroma_db/            # Vector database
├── docker-compose.yml        # MongoDB setup
├── .gitignore
└── README.md
```

## 🔌 API Endpoints

### Upload Document
```http
POST /upload
Content-Type: multipart/form-data

Body: file (PDF)

Response: {
  "message": "Document uploaded and processed successfully",
  "filename": "document.pdf",
  "chunks_created": 27
}
```

### Query Assistant
```http
POST /query
Content-Type: application/json

Body: {
  "question": "What is the remote work policy?",
  "session_id": "optional-session-id"
}

Response: {
  "answer": "According to the company policy...",
  "sources": [...],
  "session_id": "..."
}
```

### Get History
```http
GET /history?limit=10

Response: {
  "history": [...],
  "count": 10
}
```

### Health Check
```http
GET /health

Response: {
  "status": "healthy",
  "vector_db": "chroma",
  "database": "mongodb",
  "llm": "groq"
}
```

## 🔒 Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# Groq API Configuration
GROQ_API_KEY=your_groq_api_key_here

# MongoDB Configuration
MONGO_URI=mongodb://admin:password@localhost:27017
DB_NAME=corporate_ai
COLLECTION_NAME=query_logs
```

## 🧪 Testing

### Test Document Upload
1. Navigate to http://localhost:5173
2. Click "Upload PDF"
3. Select a PDF file
4. Wait for processing confirmation

### Test Query
1. Type a question about your uploaded document
2. Press Enter or click Send
3. View the AI-generated answer with source citations

### View MongoDB Logs
- Visit http://localhost:8081 (Mongo Express)
- Navigate to `corporate_ai` → `query_logs`

## 📊 Monitoring & Analytics

### MongoDB Logging
All queries are logged with:
- Question text
- Generated answer
- Source documents used
- Timestamp
- Session ID
- Model metadata

### Vector Database Stats
```python
# Check collection size
from assistant import get_collection_stats
stats = get_collection_stats()
print(f"Documents in vector DB: {stats['count']}")
```



## 🚧 Roadmap

- [ ] User authentication & authorization
- [ ] Multi-user document spaces
- [ ] Advanced search filters
- [ ] Export chat history
- [ ] Analytics dashboard
- [ ] Batch document processing
- [ ] Document versioning
- [ ] Microsoft Office format support

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **LangChain** - RAG framework
- **Groq** - Lightning-fast LLM inference
- **ChromaDB** - Vector database
- **FastAPI** - Modern Python web framework
- **React Team** - UI library



## Corporate Use

This system is designed for enterprise deployment. For production use:
- Scale MongoDB with replica sets
- Use managed vector database (Pinecone, Weaviate)
- Implement rate limiting
- Add authentication layer
- Enable HTTPS
- Use environment-specific configurations

---
