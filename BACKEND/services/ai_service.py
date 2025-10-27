"""
AI Service.
Handles AI interactions, response generation, and validation.
"""

import os
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass

from groq import Groq
from fastapi import HTTPException

from .prompts import PromptTemplates, MessageBuilder

logger = logging.getLogger(__name__)


@dataclass
class AIResponse:
    """Response from AI service with metadata."""
    content: str
    is_valid: bool
    model_used: str
    temperature: float
    validation_details: Dict[str, Any]


class ResponseValidator:
    """Validates AI responses for hallucination and relevance."""
    
    def __init__(self):
        self.hallucination_indicators = PromptTemplates.get_hallucination_indicators()
    
    def validate_response_relevance(self, response: str, context: str) -> Dict[str, Any]:
        """
        Validate if the response is based on the provided context.
        
        Args:
            response: AI generated response
            context: Source context from documents
            
        Returns:
            Dictionary with validation results
        """
        if not context or not response:
            return {
                "is_valid": False,
                "reason": "empty_context_or_response",
                "indicators_found": []
            }
        
        # Check for hallucination indicators
        response_lower = response.lower()
        found_indicators = []
        
        for indicator in self.hallucination_indicators:
            if indicator in response_lower:
                found_indicators.append(indicator)
                logger.warning(f"Potential hallucination detected: '{indicator}' found in response")
        
        is_valid = len(found_indicators) == 0
        
        return {
            "is_valid": is_valid,
            "reason": "hallucination_indicators" if not is_valid else "valid",
            "indicators_found": found_indicators,
            "total_indicators_checked": len(self.hallucination_indicators)
        }


class AIService:
    """Service for AI interactions and response generation."""
    
    def __init__(self, model_name: str = "llama-3.1-8b-instant", temperature: float = 0.1):
        """
        Initialize AI service.
        
        Args:
            model_name: Name of the model to use
            temperature: Temperature for response generation
        """
        self.model_name = model_name
        self.temperature = temperature
        self.validator = ResponseValidator()
        
        # Validate API key
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            logger.error("GROQ_API_KEY not found in environment variables")
            raise ValueError("GROQ_API_KEY not configured")
        
        logger.info(f"AI Service initialized with model: {model_name}, temperature: {temperature}")

    def _create_client(self) -> Groq:
        """Create GROQ client."""
        return Groq(api_key=self.api_key)

    def generate_response(self, prompt: str, context: str) -> AIResponse:
        """
        Generate AI response using GROQ API with strict guardrails.
        
        Args:
            prompt: User's question/prompt
            context: Document context to base response on
            
        Returns:
            AIResponse with generated content and validation results
            
        Raises:
            HTTPException: If AI service fails
        """
        # Check if context is empty or insufficient
        if not context or len(context.strip()) < 10:
            return AIResponse(
                content=PromptTemplates.get_fallback_message("no_context"),
                is_valid=True,  # Fallback messages are considered valid
                model_used=self.model_name,
                temperature=self.temperature,
                validation_details={"reason": "no_context", "fallback_used": True}
            )
        
        try:
            client = self._create_client()
            
            # Build system prompt and messages
            system_prompt = PromptTemplates.get_document_qa_prompt(context)
            messages = MessageBuilder.build_chat_messages(system_prompt, prompt)
            
            # Generate response
            response = client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=self.temperature
            )
            
            generated_content = response.choices[0].message.content
            
            # Validate response
            validation_results = self.validator.validate_response_relevance(generated_content, context)
            
            # If validation fails, use fallback message
            if not validation_results["is_valid"]:
                logger.warning("Response failed validation, using fallback message")
                final_content = PromptTemplates.get_fallback_message("validation_failed")
                validation_results["fallback_used"] = True
            else:
                final_content = generated_content
                validation_results["fallback_used"] = False
            
            return AIResponse(
                content=final_content,
                is_valid=validation_results["is_valid"],
                model_used=self.model_name,
                temperature=self.temperature,
                validation_details=validation_results
            )
            
        except Exception as e:
            logger.error(f"Error generating response with GROQ: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to generate AI response")

    def preview_context_processing(self, context: str) -> Dict[str, Any]:
        """
        Preview how context would be processed without generating a response.
        
        Args:
            context: Document context
            
        Returns:
            Dictionary with context processing information
        """
        context_length = len(context) if context else 0
        context_words = len(context.split()) if context else 0
        
        return {
            "context_length": context_length,
            "context_words": context_words,
            "context_sufficient": context_length >= 10,
            "would_use_fallback": context_length < 10,
            "system_prompt_preview": PromptTemplates.get_document_qa_prompt(context[:200] + "..." if context_length > 200 else context)
        }

    def get_service_info(self) -> Dict[str, Any]:
        """
        Get information about the AI service configuration.
        
        Returns:
            Dictionary with service information
        """
        return {
            "model_name": self.model_name,
            "temperature": self.temperature,
            "api_configured": bool(self.api_key),
            "validator_indicators_count": len(self.validator.hallucination_indicators),
            "service_status": "ready"
        }

    def update_temperature(self, new_temperature: float):
        """
        Update the temperature setting.
        
        Args:
            new_temperature: New temperature value (0.0 to 1.0)
        """
        if not 0.0 <= new_temperature <= 1.0:
            raise ValueError("Temperature must be between 0.0 and 1.0")
        
        old_temp = self.temperature
        self.temperature = new_temperature
        logger.info(f"Temperature updated from {old_temp} to {new_temperature}")

    def test_connection(self) -> Dict[str, Any]:
        """
        Test connection to GROQ API.
        
        Returns:
            Dictionary with connection test results
        """
        try:
            client = self._create_client()
            
            # Simple test request
            test_messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Connection test successful'"}
            ]
            
            response = client.chat.completions.create(
                model=self.model_name,
                messages=test_messages,
                temperature=0.1,
                max_tokens=10
            )
            
            return {
                "status": "success",
                "model_used": self.model_name,
                "response_received": bool(response.choices[0].message.content)
            }
            
        except Exception as e:
            logger.error(f"Connection test failed: {str(e)}")
            return {
                "status": "failed",
                "error": str(e),
                "model_used": self.model_name
            }