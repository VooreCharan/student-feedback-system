import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this')
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://localhost/student_feedback')
    
    # AI Services
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Email
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
    SENDER_EMAIL = os.getenv('SENDER_EMAIL')
    
    # Session
    SESSION_TIMEOUT_HOURS = 24
    
    # Security
    BCRYPT_LOG_ROUNDS = 12
    
    # APScheduler
    SCHEDULER_API_ENABLED = True
