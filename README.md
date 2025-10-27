# 🤖 Chatbot RAG (Retrieval-Augmented Generation)

Este mini proyecto demuestra cómo combinar **modelos de lenguaje (LLMs)** con **recuperación de información** para crear un Chatbot que **lee y entiende documentos PDF**.

---

## 🚀 Características principales
- 📄 Extracción de texto con **PyMuPDF**, **Pytesseract** y **EasyOCR**  
- 🧠 Generación de **embeddings** con **SentenceTransformers**  
- 🔍 Búsqueda semántica con **FAISS**  
- ⚙️ Backend construido con **FastAPI**  
- 🔐 Variables de entorno gestionadas con **python-dotenv**  
- 🤝 Integración con la **API de Groq** para respuestas contextuales  

---

## ⚙️ Instalación rápida

```bash
git clone https://github.com/Diana-Cristin/Chatbot_rag.git
cd Chatbot_rag/BACKEND
python -m venv venv
venv\Scripts\activate   # En Windows
pip install -r requirements.txt
uvicorn index:app --reload
```

Crea un archivo `.env` con tus claves:
```
GROQ_API_KEY=tu_clave_aqui
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

---

## 💬 Uso
1. Sube un archivo PDF.  
2. El sistema extrae texto, genera embeddings y los indexa.  
3. Realiza preguntas en lenguaje natural sobre el contenido.  

---

## 🧩 Tecnologías
Python · FastAPI · PyMuPDF · Pytesseract · EasyOCR · FAISS · SentenceTransformers · Groq API

---

## 👩‍💻 Autora
**Diana Cristin**  
Proyecto educativo sobre **IA aplicada a la comprensión de documentos**  
📎 [LinkedIn](https://www.linkedin.com/in/diana-cristin) · [GitHub](https://github.com/Diana-Cristin)
