# Imports necesarios
import os
import glob
import logging
from dotenv import load_dotenv
load_dotenv()
import io
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import easyocr
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from groq import Groq
from fastapi import FastAPI, UploadFile, Query, HTTPException
import uvicorn
from pyngrok import ngrok
import nest_asyncio
from typing import List, Dict

# Import our new OCR service
from services.ocr_service import OCRService, TesseractProcessor, EasyOCRProcessor
from services.exceptions import OCRException

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize OCR service with processors
tesseract_processor = TesseractProcessor()
easyocr_processor = EasyOCRProcessor(['es'])
ocr_service = OCRService(tesseract_processor, easyocr_processor, default_method="tesseract")

# Inicializar modelo de embeddings y estado global
model = SentenceTransformer('all-MiniLM-L6-v2')
documents: List[str] = []
processed_documents: Dict[str, str] = {}  # filename -> extracted text
index = None


# Document processing functions
def process_pdf_document(pdf_path: str, method: str = "tesseract") -> str:
    """Process a PDF document and extract text using OCR service."""
    try:
        logger.info(f"Processing PDF: {pdf_path} with method: {method}")
        text = ocr_service.extract_text_from_pdf(pdf_path, method=method)
        logger.info(f"Successfully processed {pdf_path}, extracted {len(text)} characters")
        return text
    except Exception as e:
        logger.error(f"Failed to process PDF {pdf_path}: {str(e)}")
        raise


def preload_existing_documents():
    """Preload and process all PDF documents in the content directory."""
    content_dir = "./content"
    
    # Create content directory if it doesn't exist
    os.makedirs(content_dir, exist_ok=True)
    
    # Find all PDF files in the content directory
    pdf_files = glob.glob(os.path.join(content_dir, "*.pdf"))
    
    if not pdf_files:
        logger.info("No existing PDF documents found in content directory")
        return
    
    logger.info(f"Found {len(pdf_files)} existing PDF documents to preload")
    
    all_texts = []
    for pdf_path in pdf_files:
        try:
            filename = os.path.basename(pdf_path)
            logger.info(f"Preloading document: {filename}")
            
            # Process the PDF
            text = process_pdf_document(pdf_path)
            
            # Store the processed text
            processed_documents[filename] = text
            all_texts.append(text)
            
            logger.info(f"Successfully preloaded: {filename}")
            
        except Exception as e:
            logger.error(f"Failed to preload {pdf_path}: {str(e)}")
            continue
    
    # Create index with all preloaded documents
    if all_texts:
        logger.info(f"Creating search index with {len(all_texts)} documents")
        create_index(all_texts)
        logger.info("Document preloading completed successfully")
    else:
        logger.warning("No documents were successfully preloaded")

# RAG helpers
def chunk_text(text: str, chunk_size: int = 500) -> List[str]:
    """Divide el texto en chunks de un tamaño específico."""
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = ' '.join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks


def create_index(texts: List[str]):
    """Crea/actualiza el índice FAISS a partir de una lista de textos (chunks o documentos)."""
    global documents, index
    
    if not texts:
        logger.warning("No texts provided to create index")
        return None
    
    # Dividir cada texto en chunks
    all_chunks = []
    for text in texts:
        if text.strip():  # Only process non-empty texts
            chunks = chunk_text(text)
            all_chunks.extend(chunks)
    
    if not all_chunks:
        logger.warning("No valid chunks created from texts")
        return None
    
    documents = all_chunks
    logger.info(f"Creating index with {len(documents)} chunks")

    # Generar embeddings para cada chunk (usar numpy para compatibilidad con FAISS)
    embeddings = model.encode(documents, convert_to_numpy=True)
    embeddings = np.asarray(embeddings, dtype='float32')

    # Crear el índice FAISS
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)
    logger.info(f"Successfully created FAISS index with {len(documents)} chunks")
    return index


def search_index(query: str, k: int = 3) -> List[str]:
    """Buscando los chunks más relevantes para la consulta."""
    if index is None:
        return []
    query_embedding = model.encode([query], convert_to_numpy=True)
    query_embedding = np.asarray(query_embedding, dtype='float32')
    distances, indices = index.search(query_embedding.reshape(1, -1), k)
    return [documents[i] for i in indices[0] if i != -1]

#GROQ
def generate_response(prompt, context):
    """Generate AI response using GROQ API."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        logger.error("GROQ_API_KEY not found in environment variables")
        raise HTTPException(status_code=500, detail="AI service not configured")
    
    try:
        client = Groq(api_key=api_key)
        messages = [
            {"role": "system", "content": f"Contexto: {context}"},
            {"role": "user", "content": prompt}
        ]
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            temperature=0.5
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error generating response with GROQ: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate AI response")

# FASTAPI
app = FastAPI()


@app.on_event("startup")
async def startup_event():
    """Initialize the application by preloading existing documents."""
    logger.info("Starting PDF Chat Backend...")
    logger.info("Preloading existing documents...")
    try:
        preload_existing_documents()
        logger.info("Application startup completed successfully")
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        # Don't fail startup, just log the error


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "pdf-chat-backend"}


@app.get("/documents")
async def list_documents():
    """List all processed documents."""
    return {
        "documents": list(processed_documents.keys()),
        "total_documents": len(processed_documents),
        "index_status": "ready" if index is not None else "not_ready"
    }


@app.post("/upload_pdf")
async def upload_pdf(file: UploadFile):
    """Upload and process a new PDF document."""
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Usar una ruta relativa y crear la carpeta si no existe
    content_dir = "./content"
    os.makedirs(content_dir, exist_ok=True)
    pdf_path = os.path.join(content_dir, file.filename)
    
    try:
        # Save uploaded file
        with open(pdf_path, "wb") as f:
            f.write(file.file.read())
        
        logger.info(f"Uploaded file saved: {file.filename}")
        
        # Process the PDF using our OCR service
        text = process_pdf_document(pdf_path)
        
        # Store the processed text
        processed_documents[file.filename] = text
        
        # Recreate index with all documents (including existing ones)
        all_texts = list(processed_documents.values())
        create_index(all_texts)
        
        return {
            "status": "PDF procesado exitosamente",
            "filename": file.filename,
            "text_length": len(text),
            "total_documents": len(processed_documents)
        }
        
    except Exception as e:
        logger.error(f"Error processing uploaded PDF {file.filename}: {str(e)}")
        # Clean up the file if processing failed
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@app.post("/chat")
async def chat(q: str = Query(...)):
    """Chat with the processed documents."""
    if index is None:
        if not processed_documents:
            raise HTTPException(
                status_code=400, 
                detail="No documents available. Please upload a PDF or ensure documents are preloaded."
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Search index not available. Please try again."
            )
    
    if not q.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        # Search for relevant context
        context_chunks = search_index(q)
        context = "\n".join(context_chunks)
        
        if not context.strip():
            logger.warning(f"No relevant context found for query: {q}")
            context = "No se encontró información relevante en los documentos."
        
        # Generate response
        response = generate_response(q, context)
        
        return {
            "response": response,
            "context_chunks_found": len(context_chunks),
            "documents_searched": len(processed_documents)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail="Error processing chat request")


# Permitir anidamiento de loops de eventos (para entornos que lo requieran)
nest_asyncio.apply()


if __name__ == "__main__":
    # Evitar ejecutar al importar el módulo. Arranque configurable por PORT env var.
    port = int(os.getenv("PORT", 8080))
    print(f"Iniciando server en el puerto {port}")
    uvicorn.run(app, host="0.0.0.0", port=port)