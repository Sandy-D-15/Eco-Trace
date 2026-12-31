"""
Database Initialization Helper for EcoTrace
Ensures 'ecotrace_db' database exists in MySQL if running,
or reports connection state.
"""
import os
import pymysql
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend'))
load_dotenv(os.path.join(basedir, '.env'))

db_user = os.getenv('DB_USER', 'root')
db_pass = os.getenv('DB_PASSWORD', '')
db_host = os.getenv('DB_HOST', 'localhost')
db_port = int(os.getenv('DB_PORT', '3306'))
db_name = os.getenv('DB_NAME', 'ecotrace_db')

def setup_mysql_database():
    print(f"Connecting to MySQL server at {db_host}:{db_port} as user '{db_user}'...")
    try:
        connection = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_pass,
            port=db_port,
            charset='utf8mb4'
        )
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            print(f"[SUCCESS] Database '{db_name}' verified / created successfully on MySQL!")
        connection.close()
        return True
    except Exception as e:
        print(f"[NOTICE] Could not connect to MySQL server ({e}).")
        print(f"If you are using XAMPP, open XAMPP Control Panel and click 'Start' next to MySQL.")
        print(f"Development fallback to SQLite is currently active for seamless local progress.")
        return False

if __name__ == '__main__':
    setup_mysql_database()

