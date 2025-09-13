from app import app, db
import logging

logger = logging.getLogger(__name__)

def reset_database():
    with app.app_context():
        logger.info("Dropping all tables...")
        db.drop_all()
        logger.info("Creating all tables...")
        db.create_all()
        logger.info("Database reset complete!")

if __name__ == "__main__":
    reset_database()
