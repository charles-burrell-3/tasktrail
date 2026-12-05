import os

from dotenv import load_dotenv

# Read the .env file (if there is one) into the environment.
# Variables that are already set in the environment win over the file.
load_dotenv()


class Config:
    """Settings shared by every environment."""

    APP_NAME = "TaskTrail"
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SESSION_COOKIE_SAMESITE = "Lax"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///tasktrail.db")


class DevelopmentConfig(Config):
    """For working on your own computer."""

    DEBUG = True


class TestingConfig(Config):
    """For automated tests (Module 9): a fixed key and a throwaway database."""

    TESTING = True
    SECRET_KEY = "testing-only-not-a-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """For the real, deployed app."""

    DEBUG = False
    SESSION_COOKIE_SECURE = True


configs = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
