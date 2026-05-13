import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    
    # --- WRITE YOUR MODEL ID HERE ---
    MODEL_NAME = "llama-3.3-70b-versatile"
    # --------------------------------

    @staticmethod
    def validate():
        if not Config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set in .env")

config = Config()
