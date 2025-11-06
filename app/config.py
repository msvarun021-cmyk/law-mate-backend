import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '..', '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, '..', 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # API Keys
    GNEWS_API_KEY = os.environ.get('GNEWS_API_KEY')
    HF_API_KEY = os.environ.get('HF_API_KEY')
    HF_MODEL_URL = "https://api-inference.huggingface.co/models/flan-t5-large" # Example model