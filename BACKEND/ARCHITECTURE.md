# Backend Architecture

## Estructura Modular Refactorizada

El backend ha sido completamente refactorizado para seguir las mejores prácticas de arquitectura de software, separando responsabilidades y mejorando la mantenibilidad.

## Estructura de Directorios

```
BACKEND/
├── api/
│   ├── __init__.py
│   └── routes.py              # Rutas de FastAPI y endpoints
├── config/
│   ├── __init__.py
│   ├── settings.py            # Configuraciones existentes
│   └── app_config.py          # Nueva configuración centralizada
├── models/
│   ├── __init__.py
│   ├── document.py            # Modelos de datos existentes
│   └── response.py
├── services/
│   ├── __init__.py
│   ├── ocr_service.py         # Servicio OCR existente
│   ├── exceptions.py          # Excepciones existentes
│   ├── prompts.py             # 🆕 Plantillas de prompts centralizadas
│   ├── rag_service.py         # 🆕 Servicio RAG (embeddings y búsqueda)
│   ├── document_service.py    # 🆕 Servicio de gestión de documentos
│   └── ai_service.py          # 🆕 Servicio de IA con guardrails
├── tests/
│   ├── __init__.py
│   ├── test_models.py         # Tests existentes
│   └── test_ocr_service.py
├── utils/
│   └── __init__.py
└── index.py                   # 🔄 Punto de entrada simplificado
```

## Servicios Principales

### 1. Document Service (`services/document_service.py`)
**Responsabilidad**: Gestión y procesamiento de documentos PDF

**Funcionalidades**:
- Procesamiento de PDFs con OCR
- Almacenamiento de documentos
- Precarga de documentos existentes
- Gestión del directorio de contenido
- Estadísticas de documentos

**Métodos principales**:
- `process_pdf_document()`: Procesa un PDF con OCR
- `preload_existing_documents()`: Carga documentos existentes
- `save_uploaded_file()`: Guarda archivos subidos
- `get_all_document_texts()`: Obtiene todos los textos procesados

### 2. RAG Service (`services/rag_service.py`)
**Responsabilidad**: Retrieval-Augmented Generation y búsqueda semántica

**Funcionalidades**:
- Chunking de texto inteligente
- Generación de embeddings
- Índice FAISS para búsqueda vectorial
- Filtrado por similitud semántica
- Gestión del índice de búsqueda

**Métodos principales**:
- `chunk_text()`: Divide texto en chunks
- `create_index()`: Crea índice FAISS
- `search_similar_chunks()`: Búsqueda con filtrado
- `get_context_from_chunks()`: Combina chunks en contexto

### 3. AI Service (`services/ai_service.py`)
**Responsabilidad**: Interacciones con IA y generación de respuestas

**Funcionalidades**:
- Integración con GROQ API
- Validación de respuestas contra alucinaciones
- Aplicación de guardrails estrictos
- Gestión de prompts del sistema
- Pruebas de conectividad

**Métodos principales**:
- `generate_response()`: Genera respuesta con guardrails
- `test_connection()`: Prueba conexión con API
- `preview_context_processing()`: Previsualiza procesamiento

### 4. Prompt Templates (`services/prompts.py`)
**Responsabilidad**: Gestión centralizada de prompts y plantillas

**Funcionalidades**:
- Plantillas de prompts del sistema
- Mensajes de fallback
- Indicadores de alucinación
- Constructor de mensajes
- Resúmenes de calidad de contexto

**Clases principales**:
- `PromptTemplates`: Plantillas centralizadas
- `MessageBuilder`: Constructor de mensajes para IA

### 5. API Routes (`api/routes.py`)
**Responsabilidad**: Endpoints de FastAPI y orquestación de servicios

**Funcionalidades**:
- Definición de rutas HTTP
- Validación de entrada
- Orquestación entre servicios
- Manejo de errores HTTP
- Respuestas estructuradas

**Endpoints principales**:
- `POST /upload_pdf`: Subida de documentos
- `POST /chat`: Chat con documentos
- `GET /context_preview`: Previsualización de contexto
- `GET /service_status`: Estado de servicios
- `GET /config`: Configuración actual

## Configuración Centralizada

### App Config (`config/app_config.py`)
**Responsabilidad**: Configuración centralizada de toda la aplicación

**Configuraciones**:
- `RAGConfig`: Configuración del servicio RAG
- `AIConfig`: Configuración del servicio de IA
- `DocumentConfig`: Configuración de documentos
- `AppConfig`: Configuración principal

**Variables de entorno soportadas**:
```bash
# Servidor
PORT=8080
DEBUG=false
LOG_LEVEL=INFO

# RAG
RAG_MODEL_NAME=all-MiniLM-L6-v2
RAG_CHUNK_SIZE=500
RAG_SIMILARITY_THRESHOLD=1.5

# IA
AI_MODEL_NAME=llama-3.1-8b-instant
AI_TEMPERATURE=0.1
GROQ_API_KEY=your_api_key

# Documentos
CONTENT_DIR=./content
DEFAULT_OCR_METHOD=tesseract
```

## Beneficios de la Refactorización

### 1. **Separación de Responsabilidades**
- Cada servicio tiene una responsabilidad específica
- Fácil mantenimiento y testing
- Código más legible y organizado

### 2. **Configuración Centralizada**
- Todas las configuraciones en un lugar
- Fácil modificación sin cambiar código
- Soporte para variables de entorno

### 3. **Prompts Centralizados**
- Todos los prompts en un archivo
- Fácil modificación y versionado
- Consistencia en las interacciones con IA

### 4. **Testabilidad Mejorada**
- Servicios independientes fáciles de testear
- Mocking simplificado
- Tests unitarios más específicos

### 5. **Escalabilidad**
- Fácil agregar nuevos servicios
- Intercambio de implementaciones
- Configuración flexible por entorno

### 6. **Mantenibilidad**
- Código más pequeño y enfocado
- Dependencias claras entre módulos
- Debugging más sencillo

## Migración desde la Versión Anterior

### Cambios Principales:
1. **index.py**: Reducido de ~400 líneas a ~50 líneas
2. **Lógica distribuida**: Separada en 4 servicios especializados
3. **Configuración**: Centralizada y configurable por entorno
4. **Prompts**: Extraídos a archivo dedicado
5. **API**: Rutas organizadas en módulo separado

### Compatibilidad:
- ✅ Todos los endpoints existentes funcionan igual
- ✅ Misma funcionalidad de guardrails
- ✅ Misma calidad de respuestas
- ✅ Configuración por variables de entorno

### Nuevas Funcionalidades:
- 🆕 Endpoint `/config` para ver configuración
- 🆕 Endpoint `/service_status` para estado detallado
- 🆕 Mejor logging y debugging
- 🆕 Validación mejorada de respuestas
- 🆕 Métricas más detalladas

## Uso y Desarrollo

### Iniciar la Aplicación:
```bash
cd BACKEND
python index.py
```

### Agregar Nuevo Servicio:
1. Crear archivo en `services/`
2. Definir clase de servicio
3. Agregar configuración en `app_config.py`
4. Integrar en `routes.py`
5. Agregar tests correspondientes

### Modificar Prompts:
1. Editar `services/prompts.py`
2. Usar `PromptTemplates` para acceder
3. No requiere reinicio de servicios

### Configurar Entorno:
1. Copiar `.env.example` a `.env`
2. Configurar variables necesarias
3. Reiniciar aplicación

Esta arquitectura modular proporciona una base sólida para el crecimiento y mantenimiento futuro de la aplicación.