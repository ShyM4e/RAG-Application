from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
from pathlib import Path
import requests

# Simple document processing
from PyPDF2 import PdfReader
from PIL import Image
import pytesseract

# Embeddings and Vector Store
try:
    from sentence_transformers import SentenceTransformer
    import faiss
    import numpy as np
    HAS_EMBEDDINGS = True
except:
    HAS_EMBEDDINGS = False
    print("Warning: sentence-transformers or faiss not installed. Using simple search.")

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Global storage
documents_store = []  # List of document texts
embeddings_store = None  # FAISS index
embedding_model = None

if HAS_EMBEDDINGS:
    print("Loading embedding model...")
    embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    print("✓ Embedding model loaded")

class QueryRequest(BaseModel):
    query: str
    num_questions: Optional[int] = 5

class SummaryRequest(BaseModel):
    focus_points: Optional[List[str]] = []

class ChatRequest(BaseModel):
    message: str

# Helper Functions
def process_pdf(file_path: str) -> str:
    """Extract text from PDF"""
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error processing PDF: {str(e)}"

def process_image(file_path: str) -> str:
    """Extract text from image using OCR"""
    try:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text if text.strip() else "No text found in image"
    except Exception as e:
        return f"Error processing image: {str(e)}"

def process_text(file_path: str) -> str:
    """Read text file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    text_len = len(text)
    
    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        start += (chunk_size - overlap)
    
    return chunks

def create_embeddings(texts: List[str]):
    """Create FAISS vector store"""
    global embeddings_store
    
    if not HAS_EMBEDDINGS:
        return None
    
    print(f"Creating embeddings for {len(texts)} chunks...")
    embeddings = embedding_model.encode(texts, show_progress_bar=True)
    
    # Create FAISS index
    dimension = embeddings.shape[1]
    embeddings_store = faiss.IndexFlatL2(dimension)
    embeddings_store.add(np.array(embeddings).astype('float32'))
    
    print(f"✓ FAISS index created with {embeddings_store.ntotal} vectors")
    return embeddings_store

def search_documents(query: str, top_k: int = 5) -> List[str]:
    """Search documents using embeddings or keywords"""
    global documents_store, embeddings_store
    
    if HAS_EMBEDDINGS and embeddings_store is not None:
        # Semantic search with embeddings
        query_embedding = embedding_model.encode([query])
        distances, indices = embeddings_store.search(
            np.array(query_embedding).astype('float32'), 
            min(top_k, embeddings_store.ntotal)
        )
        return [documents_store[i] for i in indices[0]]
    else:
        # Simple keyword search
        query_lower = query.lower()
        results = []
        for doc in documents_store:
            score = sum(1 for word in query_lower.split() if word in doc.lower())
            if score > 0:
                results.append((score, doc))
        results.sort(reverse=True, key=lambda x: x[0])
        return [doc for _, doc in results[:top_k]]

def call_ollama(prompt: str, timeout: int = 300) -> str:
    """Call Ollama API with configurable timeout"""
    try:
        print(f"Calling Ollama (timeout: {timeout}s)...")
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2",
                "prompt": prompt,
                "stream": False
            },
            timeout=timeout
        )
        if response.status_code == 200:
            result = response.json().get("response", "No response generated")
            print("✓ Ollama response received")
            return result
        else:
            return f"Error: Ollama returned status {response.status_code}"
    except requests.exceptions.Timeout:
        return "Error: Ollama request timed out. The response is taking too long. Try asking a simpler question or reduce the document size."
    except requests.exceptions.ConnectionError:
        return "Error: Cannot connect to Ollama. Make sure Ollama is running (ollama serve)"
    except Exception as e:
        return f"Error calling Ollama: {str(e)}"

# API Endpoints

@app.get("/")
async def root():
    return {
        "message": "RAG Application API with FAISS + Ollama",
        "status": "running",
        "framework": "Custom RAG with FAISS" if HAS_EMBEDDINGS else "Simple Keyword Search",
        "documents": len(documents_store),
        "embeddings": "enabled" if HAS_EMBEDDINGS else "disabled"
    }

@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """Upload and process multiple files"""
    global documents_store, embeddings_store
    
    try:
        new_texts = []
        processed_files = 0
        
        print(f"\nProcessing {len(files)} files...")
        
        for file in files:
            file_path = UPLOAD_DIR / file.filename
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            try:
                if file.filename.lower().endswith('.pdf'):
                    text = process_pdf(str(file_path))
                elif file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    text = process_image(str(file_path))
                elif file.filename.lower().endswith('.txt'):
                    text = process_text(str(file_path))
                else:
                    continue
                
                if text and not text.startswith("Error"):
                    chunks = chunk_text(text)
                    new_texts.extend(chunks)
                    processed_files += 1
                    print(f"✓ Processed: {file.filename} ({len(chunks)} chunks)")
            except Exception as e:
                print(f"✗ Error processing {file.filename}: {e}")
                continue
        
        if not new_texts:
            raise HTTPException(status_code=400, detail="No valid documents could be processed")
        
        # Add to store
        documents_store.extend(new_texts)
        
        # Create embeddings
        if HAS_EMBEDDINGS:
            create_embeddings(documents_store)
        
        return {
            "message": "Files uploaded and processed successfully",
            "files_processed": processed_files,
            "chunks_created": len(new_texts),
            "total_chunks": len(documents_store),
            "framework": "FAISS + Embeddings" if HAS_EMBEDDINGS else "Keyword Search"
        }
    
    except Exception as e:
        print(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    """Chat with documents"""
    
    if not documents_store:
        raise HTTPException(status_code=400, detail="No documents uploaded yet. Please upload documents first.")
    
    try:
        # Search for relevant documents
        relevant_docs = search_documents(request.message, top_k=3)
        
        if not relevant_docs:
            return {
                "response": "I couldn't find relevant information in the uploaded documents to answer your question.",
                "sources": 0
            }
        
        context = "\n\n".join(relevant_docs)
        
        prompt = f"""Based on the following context from uploaded documents, answer the question.

Context:
{context[:2000]}

Question: {request.message}

Provide a clear and concise answer based only on the context above:"""
        
        response = call_ollama(prompt, timeout=180)
        
        return {
            "response": response,
            "sources": len(relevant_docs),
            "contexts": relevant_docs
        }
    
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-summary")
async def generate_summary(request: SummaryRequest):
    """Generate summary from uploaded documents"""
    
    if not documents_store:
        raise HTTPException(status_code=400, detail="No documents uploaded yet")
    
    try:
        # Get representative chunks - reduced from 10 to 5 for faster processing
        sample_size = min(5, len(documents_store))
        sample_docs = documents_store[:sample_size]
        context = "\n\n".join(sample_docs)
        
        focus_points_text = ""
        if request.focus_points:
            focus_points_text = f"\nPay special attention to: {', '.join(request.focus_points)}"
        
        prompt = f"""Based on the following content from uploaded documents, generate a comprehensive summary.
{focus_points_text}

Content:
{context[:2000]}

Provide a well-structured summary covering:
1. Main topics and themes
2. Key points and important information
3. Critical insights and takeaways

Summary:"""
        
        summary = call_ollama(prompt, timeout=300)
        
        return {
            "summary": summary,
            "sources_used": sample_size
        }
    
    except Exception as e:
        print(f"Summary error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-mcq")
async def generate_mcq(request: QueryRequest):
    """Generate MCQ exam"""
    
    if not documents_store:
        raise HTTPException(status_code=400, detail="No documents uploaded yet")
    
    try:
        # Reduced from 15 to 8 chunks for faster processing
        sample_size = min(8, len(documents_store))
        sample_docs = documents_store[:sample_size]
        context = "\n\n".join(sample_docs)
        
        prompt = f"""Based on the following content, generate {request.num_questions} multiple-choice questions (MCQ).

Content:
{context[:2500]}

For each question, provide:
- Question text
- 4 options (A, B, C, D)
- Correct answer
- Brief explanation

Format each question as:
Q[number]: [Question text]
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]
Correct Answer: [Letter]
Explanation: [Brief explanation]

Generate {request.num_questions} questions:"""
        
        mcq_response = call_ollama(prompt, timeout=300)
        
        return {
            "mcq_exam": mcq_response,
            "num_questions": request.num_questions
        }
    
    except Exception as e:
        print(f"MCQ error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/clear")
async def clear_data():
    """Clear all uploaded files and data"""
    global documents_store, embeddings_store
    
    try:
        for file in UPLOAD_DIR.glob("*"):
            file.unlink()
        
        documents_store = []
        embeddings_store = None
        
        print("✓ All data cleared")
        
        return {"message": "All data cleared successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("=" * 70)
    print("🚀 RAG Application with FAISS + Ollama (Optimized)")
    print("=" * 70)
    if HAS_EMBEDDINGS:
        print("✓ Framework: Custom RAG with sentence-transformers + FAISS")
    else:
        print("⚠ Framework: Simple Keyword Search (install sentence-transformers for embeddings)")
    print("✓ LLM: Ollama (Llama 3.2)")
    print("✓ Timeouts: Chat=180s, Summary/MCQ=300s")
    print("=" * 70)
    print("\nMake sure Ollama is running: ollama serve")
    print("API available at: http://localhost:8000")
    print("=" * 70)
    uvicorn.run(app, host="0.0.0.0", port=8000)