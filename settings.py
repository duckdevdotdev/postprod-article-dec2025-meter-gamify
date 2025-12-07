import logging
import os
from dotenv import load_dotenv

load_dotenv()

# Настройки API Exolve
EXOLVE_API_KEY = os.getenv("EXOLVE_API_KEY")
SENDER_NUMBER = os.getenv("EXOLVE_PHONE_NUMBER")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change_me")

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("HousingBot")