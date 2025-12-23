# RAG Application - MyNotebookLM

A full-stack Retrieval-Augmented Generation (RAG) application that enables intelligent document processing, semantic search, and AI-powered interactions using FAISS, sentence-transformers, and Ollama.

## 🌟 Features

- **📄 Multi-Format Document Upload**: Support for PDF, TXT, PNG, and JPG files
- **🔍 Semantic Search**: FAISS-based vector similarity search with sentence embeddings
- **💬 Interactive Chat**: Ask questions about your documents and get contextual answers
- **📋 Summary Generation**: Create comprehensive summaries with optional focus points
- **✅ MCQ Exam Generator**: Automatically generate multiple-choice questions from documents
- **🎨 Dark/Light Mode**: Toggle between elegant beige and deep purple themes
- **⚡ Real-time Processing**: Stream-like typing indicators and responsive UI

## 🏗️ Architecture

```
RAG Application
├── Frontend (React)
│   ├── Document Upload Panel
│   ├── Chat Interface
│   └── Action Controls (Summary, MCQ)
└── Backend (FastAPI)
    ├── Document Processing (PDF, Images, Text)
    ├── Text Chunking with Overlaps
    ├── FAISS Vector Database
    ├── Ollama LLM Integration
    └── RAG Pipeline
```

## 📋 Prerequisites

### System Requirements
- **Python**: 3.8+
- **Node.js**: 14+
- **Ollama**: [Download](https://ollama.ai) and running locally
- **Tesseract OCR**: Required for image text extraction

### Tesseract Installation

**Windows:**
```bash
# Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
# Install and note the installation path (typically C:\Program Files\Tesseract-OCR)
# Add to system PATH or configure in your code
```

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

## 🚀 Installation

### 1. Clone and Setup

```bash
git clone <repository-url>
cd rag-application
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### 4. Start Ollama

```bash
# Pull the Llama 3.2 model (first time only)
ollama pull llama3.2

# Start Ollama service
ollama serve
```

## 🎯 Running the Application

### Terminal 1 - Backend (FastAPI)

```bash
cd backend
python main.py
```

Expected output:
```
======================================================================
🚀 RAG Application with FAISS + Ollama (Optimized)
======================================================================
✓ Framework: Custom RAG with sentence-transformers + FAISS
✓ LLM: Ollama (Llama 3.2)
✓ Timeouts: Chat=180s, Summary/MCQ=300s
======================================================================
API available at: http://localhost:8000
```

### Terminal 2 - Frontend (React)

```bash
cd frontend
npm start
```

The app will open at `http://localhost:3000`

## 📖 Usage Guide

### 1. Upload Documents
- Click the upload area in the left panel
- Select PDF, TXT, or image files (PNG, JPG)
- Click "Upload & Process"
- System will extract text and create vector embeddings

### 2. Chat with Documents
- Type questions in the chat input
- Press Enter or click Send
- AI will search relevant document sections and provide answers

### 3. Generate Summary
- Switch to "Summary" action tab
- (Optional) Add focus points (e.g., "methodology, conclusions")
- Click "Generate Summary"
- Receive a structured summary of all documents

### 4. Create MCQ Exam
- Switch to "MCQ Exam" action tab
- Set the number of questions (1-20)
- Click "Generate MCQ"
- Get formatted multiple-choice questions with answers

### 5. Clear Data
- Click "Clear All Data" to remove uploaded documents
- Useful for starting fresh with new documents

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check & system info |
| `/upload` | POST | Upload and process files |
| `/chat` | POST | Chat with documents |
| `/generate-summary` | POST | Generate document summary |
| `/generate-mcq` | POST | Generate multiple-choice questions |
| `/clear` | DELETE | Clear all data |

### Example Requests

**Chat:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the main topic?"}'
```

**Summary:**
```bash
curl -X POST http://localhost:8000/generate-summary \
  -H "Content-Type: application/json" \
  -d '{"focus_points": ["key concepts", "methodology"]}'
```

## 🛠️ Technology Stack

### Frontend
- **React 19**: UI framework
- **CSS3**: Custom styling with theme support
- **Fetch API**: HTTP client

### Backend
- **FastAPI**: Web framework
- **FAISS**: Vector similarity search
- **sentence-transformers**: Embeddings (all-MiniLM-L6-v2)
- **Ollama**: Local LLM inference
- **PyPDF2**: PDF text extraction
- **Tesseract OCR**: Image text extraction
- **Pillow**: Image processing

## ⚙️ Configuration

### Document Processing
- **Chunk Size**: 1000 characters (configurable in chunk_text())
- **Chunk Overlap**: 200 characters
- **Top-K Search**: 3-5 most relevant chunks per query

### Timeouts
- **Chat**: 180 seconds
- **Summary/MCQ**: 300 seconds

### Model
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
- **LLM**: Ollama Llama 3.2

## 📊 File Structure

```
rag-application/
├── frontend/
│   ├── src/
│   │   ├── App.js          # Main React component
│   │   ├── App.css         # Styling
│   │   ├── index.js        # Entry point
│   │   └── index.css       # Global styles
│   ├── public/
│   ├── package.json
│   └── README.md
├── backend/
│   ├── main.py             # FastAPI application
│   ├── evaluate_rag.py     # RAGAS evaluation script
│   ├── requirements.txt
│   └── uploads/            # Uploaded documents directory
└── README.md
```

## 🧪 Evaluation

Run RAGAS evaluation to assess RAG quality:

```bash
cd backend
python evaluate_rag.py
```

Metrics evaluated:
- **Answer Relevancy**: How relevant is the answer to the question?
- **Faithfulness**: Does the answer stick to the context?
- **Context Precision**: Is the retrieved context relevant?
- **Context Recall**: Does the context contain all necessary information?

## 🐛 Troubleshooting

### Backend Issues

**"Error: Cannot connect to Ollama"**
- Ensure Ollama is running: `ollama serve`
- Check Ollama is accessible at `http://localhost:11434`

**"sentence-transformers not installed"**
- Install: `pip install sentence-transformers`
- Falls back to simple keyword search if unavailable

**"Tesseract not found for image processing"**
- Install Tesseract (see Prerequisites)
- Set path in code if needed

### Frontend Issues

**"Error: Make sure backend is running"**
- Verify backend is running on `http://localhost:8000`
- Check CORS configuration in backend

**"No text found in images"**
- Ensure image quality is good
- Check Tesseract is properly installed

### Performance

**Slow embeddings generation**
- First-time model download takes time
- Reduce chunk count for faster iteration
- Adjust chunk_size in chunk_text() function

## 📈 Performance Tips

1. **Optimize Document Size**: Split large documents before upload
2. **Adjust Chunk Size**: Smaller chunks = faster search, less context
3. **Reduce Top-K**: Use fewer search results for faster responses
4. **Use GPU**: Run Ollama with GPU support for faster inference

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review logs in the terminal
3. Open an issue on the repository

## 🔮 Future Enhancements

- [ ] Multi-user support with authentication
- [ ] Document versioning and history
- [ ] Advanced query refinement
- [ ] Streaming responses
- [ ] Multiple LLM support
- [ ] Document analytics dashboard
- [ ] Citation tracking
- [ ] Batch processing

---

**Happy Document Chatting! 🎉**
