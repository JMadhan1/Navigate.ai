from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

from app import app
import logging
import os

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# For Vercel serverless deployment
def handler(request, context):
    return app

if __name__ == '__main__':
    logger.info("Starting NAVIGATE.AI application...")
    debug_mode = os.environ.get("DEBUG", "false").lower() == "true"
    port = int(os.environ.get("PORT", 5000))
    # Local development only
    app.run(host='0.0.0.0', port=5000)
