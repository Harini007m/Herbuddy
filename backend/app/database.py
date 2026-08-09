import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Load environment variables from .env
load_dotenv()
# Also look in the parent directory just in case
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./herbuddy.db")

# Automatically create the PostgreSQL database if it doesn't exist
if DATABASE_URL.startswith("postgresql"):
    try:
        import psycopg2
        from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
        
        # Parse connection details to connect to the default 'postgres' db first
        base_url, db_name = DATABASE_URL.rsplit('/', 1)
        
        # Try connecting to the target database
        try:
            conn = psycopg2.connect(DATABASE_URL)
            conn.close()
        except psycopg2.OperationalError as e:
            if "does not exist" in str(e):
                # Target database doesn't exist, connect to base 'postgres' and create it
                conn = psycopg2.connect(f"{base_url}/postgres")
                conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
                cursor = conn.cursor()
                cursor.execute(f"CREATE DATABASE {db_name}")
                cursor.close()
                conn.close()
                print(f"Successfully auto-created database '{db_name}' on PostgreSQL server.")
    except Exception as e:
        print(f"Database auto-creation check skipped/failed: {e}")

# connect_args={"check_same_thread": False} is required only for SQLite
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
