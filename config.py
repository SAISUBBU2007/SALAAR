import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'salaar_dark_empires_secret_key_99X!'
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'game.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False