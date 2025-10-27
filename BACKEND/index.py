"""
Main application entry point.
Refactored and modularized PDF Chat Backend.
"""

import os
import logging
import uvicorn
import nest_asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import the modularized application
from api.routes import create_app

# Allow nested event loops (for environments that require it)
nest_asyncio.apply()

# Create the FastAPI app instance for uvicorn
app = create_app()

def main():
    """Main application entry point."""
    try:
        # Get port from environment variable
        port = int(os.getenv("PORT", 8080))
        
        logger.info(f"Starting PDF Chat Backend on port {port}")
        logger.info("Application successfully modularized with the following services:")
        logger.info("- Document Service: PDF processing and storage")
        logger.info("- RAG Service: Text chunking and similarity search")
        logger.info("- AI Service: Response generation with guardrails")
        logger.info("- Prompt Templates: Centralized prompt management")
        
        # Run the application
        uvicorn.run(app, host="0.0.0.0", port=port)
        
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        raise


if __name__ == "__main__":
    main()