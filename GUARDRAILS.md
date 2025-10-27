# Guardrails para Respuestas Basadas en Documentos

## Descripción

Se han implementado múltiples capas de guardrails para asegurar que el sistema solo proporcione respuestas basadas estrictamente en el contenido de los documentos cargados.

## Guardrails Implementados

### 1. Filtrado por Similitud Semántica
- **Umbral de similitud**: 1.5 (distancia L2)
- **Función**: `search_index()` con parámetro `similarity_threshold`
- **Propósito**: Solo incluye chunks de texto que sean semánticamente relevantes a la consulta

### 2. Prompt del Sistema Mejorado
- **Instrucciones estrictas** para el modelo de IA
- **Reglas explícitas**:
  - Solo responder basándose en el contexto proporcionado
  - No inventar o asumir información
  - No usar conocimiento general externo
  - Indicar claramente cuando no hay información suficiente

### 3. Validación de Respuestas
- **Función**: `validate_response_relevance()`
- **Detecta indicadores de alucinación**:
  - "en general", "típicamente", "normalmente"
  - "según mi conocimiento", "basándome en mi experiencia"
  - "es común que", "generalmente se sabe que"

### 4. Temperatura Reducida
- **Valor**: 0.1 (anteriormente 0.5)
- **Propósito**: Respuestas más determinísticas y menos creativas

### 5. Verificación de Contexto Vacío
- **Validación previa** antes de generar respuesta
- **Respuesta automática** cuando no hay contexto relevante

## Nuevos Endpoints

### `/context_preview`
Permite previsualizar el contexto que se usaría para una consulta sin generar respuesta.

**Parámetros:**
- `q`: Consulta a analizar

**Respuesta:**
```json
{
  "query": "consulta del usuario",
  "context_chunks": ["chunk1", "chunk2"],
  "chunks_found": 2,
  "total_documents": 3,
  "context_available": true
}
```

## Respuesta Mejorada del Chat

El endpoint `/chat` ahora incluye información adicional:

```json
{
  "response": "respuesta generada",
  "context_chunks_found": 2,
  "documents_searched": 3,
  "context_quality": "high|low|none",
  "response_validated": true
}
```

### Calidad del Contexto
- **high**: 2 o más chunks relevantes encontrados
- **low**: 1 chunk relevante encontrado
- **none**: No se encontraron chunks relevantes

## Comportamiento Esperado

### Cuando hay contexto relevante:
- Respuesta basada únicamente en el contenido de los documentos
- Referencias específicas al contenido cuando sea posible
- Indicación clara de la fuente de la información

### Cuando no hay contexto relevante:
- Mensaje claro indicando que no se encontró información
- Sugerencia para reformular la pregunta
- No generación de contenido inventado

### Cuando la respuesta falla la validación:
- Mensaje de fallback indicando que no se puede proporcionar respuesta confiable
- Sugerencia para verificar que la pregunta esté relacionada con el contenido

## Configuración

### Parámetros Ajustables

```python
# En search_index()
similarity_threshold = 1.5  # Umbral de similitud (menor = más estricto)
k = 5  # Número máximo de chunks a recuperar

# En generate_response()
temperature = 0.1  # Temperatura del modelo (menor = más determinístico)
```

## Monitoreo

El sistema registra información detallada en los logs:
- Distancias de similitud de los chunks encontrados
- Chunks filtrados por umbral de similitud
- Calidad del contexto para cada consulta
- Advertencias sobre posibles alucinaciones

## Pruebas Recomendadas

1. **Preguntas relacionadas con el contenido**: Deben generar respuestas precisas
2. **Preguntas no relacionadas**: Deben indicar falta de información
3. **Preguntas ambiguas**: Deben solicitar clarificación
4. **Preguntas de conocimiento general**: Deben rechazarse educadamente

## Limitaciones

- El sistema puede ser conservador y rechazar preguntas válidas si el contexto no es suficientemente similar
- La validación de alucinaciones es básica y puede no detectar todos los casos
- Depende de la calidad del OCR para extraer texto de los PDFs