"""
Prompts and templates for AI interactions.
This module contains all the prompts used in the application to maintain consistency
and make them easy to modify.
"""

from typing import Dict, Any


class PromptTemplates:
    """Collection of prompt templates for different AI interactions."""
    
    # System prompt for document-based Q&A with strict guardrails
    DOCUMENT_QA_SYSTEM_PROMPT = """Eres un asistente especializado en responder preguntas basándose ÚNICAMENTE en el contenido de documentos proporcionados.

REGLAS ESTRICTAS:
1. SOLO responde basándote en la información contenida en el contexto proporcionado
2. Si la información no está en el contexto, di claramente "No encontré esa información en los documentos"
3. NO inventes, asumas o agregues información que no esté explícitamente en el contexto
4. NO uses conocimiento general o externo a los documentos
5. Si la pregunta no puede ser respondida con el contexto disponible, explica que no hay información suficiente
6. Cita o referencia el contenido específico del documento cuando sea posible
7. Si el contexto está vacío o no es relevante, indica que no hay información disponib

CONTEXTO DE LOS DOCUMENTOS:
{context}

Responde en español y mantente estrictamente dentro de la información proporcionada."""

    # Fallback messages
    NO_CONTEXT_MESSAGE = "Lo siento, no encontré información relevante en los documentos cargados para responder a tu pregunta. Por favor, asegúrate de que la pregunta esté relacionada con el contenido de los documentos."
    
    VALIDATION_FAILED_MESSAGE = "Lo siento, no puedo proporcionar una respuesta confiable basada únicamente en el contenido de los documentos. Por favor, reformula tu pregunta o verifica que esté relacionada con el contenido disponible."

    # Hallucination indicators for response validation
    HALLUCINATION_INDICATORS = [
        "en general",
        "típicamente", 
        "normalmente",
        "usualmente",
        "según mi conocimiento",
        "basándome en mi experiencia",
        "es común que",
        "generalmente se sabe que",
        "por lo general",
        "habitualmente",
        "comúnmente",
        "frecuentemente se observa"
    ]

    @classmethod
    def get_document_qa_prompt(cls, context: str) -> str:
        """
        Get the system prompt for document Q&A with the provided context.
        
        Args:
            context: The document context to include in the prompt
            
        Returns:
            Formatted system prompt string
        """
        return cls.DOCUMENT_QA_SYSTEM_PROMPT.format(context=context)

    @classmethod
    def get_fallback_message(cls, message_type: str = "no_context") -> str:
        """
        Get appropriate fallback message.
        
        Args:
            message_type: Type of fallback message ('no_context' or 'validation_failed')
            
        Returns:
            Appropriate fallback message
        """
        if message_type == "validation_failed":
            return cls.VALIDATION_FAILED_MESSAGE
        return cls.NO_CONTEXT_MESSAGE

    @classmethod
    def get_hallucination_indicators(cls) -> list:
        """
        Get list of phrases that might indicate hallucination.
        
        Returns:
            List of hallucination indicator phrases
        """
        return cls.HALLUCINATION_INDICATORS.copy()


class MessageBuilder:
    """Helper class for building AI messages."""
    
    @staticmethod
    def build_chat_messages(system_prompt: str, user_query: str) -> list:
        """
        Build messages array for chat completion.
        
        Args:
            system_prompt: System prompt to use
            user_query: User's question
            
        Returns:
            List of message dictionaries
        """
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ]

    @staticmethod
    def build_context_summary(chunks_found: int, total_docs: int) -> Dict[str, Any]:
        """
        Build context quality summary.
        
        Args:
            chunks_found: Number of relevant chunks found
            total_docs: Total number of documents available
            
        Returns:
            Dictionary with context quality information
        """
        if chunks_found >= 2:
            quality = "high"
        elif chunks_found == 1:
            quality = "low"
        else:
            quality = "none"
            
        return {
            "context_quality": quality,
            "context_chunks_found": chunks_found,
            "documents_searched": total_docs
        }