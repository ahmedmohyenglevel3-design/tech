import os

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-this-secret')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///store.db')
