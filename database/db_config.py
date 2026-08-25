import os
import mysql.connector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_NAME = os.getenv("DB_NAME", "ecoviz_db")

def get_db_connection(use_db=True):
    """
    Establish and return a connection to the MySQL server.
    :param use_db: If True, connects directly to the DB_NAME database. If False, connects to the server only.
    """
    try:
        connection_args = {
            "host": DB_HOST,
            "port": int(DB_PORT),
            "user": DB_USER,
            "password": DB_PASSWORD
        }
        if use_db:
            connection_args["database"] = DB_NAME
            
        connection = mysql.connector.connect(**connection_args)
        return connection
    except mysql.connector.Error as err:
        print(f"Database Connection Error: {err}")
        raise err

def create_database_if_not_exists():
    """
    Connect to MySQL server without database specifier to create the database.
    """
    try:
        conn = get_db_connection(use_db=False)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME};")
        cursor.close()
        conn.close()
        print(f"Database '{DB_NAME}' verified/created.")
    except Exception as e:
        print(f"Error creating database '{DB_NAME}': {e}")
        raise e
