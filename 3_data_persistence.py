import pyodbc
import os
import config

def execute_migration():
    conn = None
    try:
        # Construct connection string
        connection_string = (
            f"Driver={config.DRIVER};"
            f"Server=tcp:{config.SERVER},1433;"
            f"Database={config.DATABASE_TENANT};"
            f"Uid={config.USERNAME};"
            f"Pwd={config.PASSWORD};"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
            "Connection Timeout=30;"
        )

        print(f"Connecting to database '{config.DATABASE_TENANT}'...")
        conn = pyodbc.connect(connection_string, autocommit=True)
        print("Connection established.")

        if not os.path.exists(config.MIGRATION_SCRIPT_PATH):
            print(f"Error: Migration script '{config.MIGRATION_SCRIPT_PATH}' not found.")
            return

        with open(config.MIGRATION_SCRIPT_PATH, 'r', encoding='utf-8') as file:
            sql_script = file.read()

        print(f"Executing migration script from '{config.MIGRATION_SCRIPT_PATH}'...")
        
        with conn.cursor() as cursor:
            cursor.execute(sql_script)
            
            while cursor.messages:
                print(cursor.messages.pop(0)[1])
        
        print("Migration execution finished.")

    except (Exception, pyodbc.Error) as error:
        print(f"Error during execution: {error}")
    finally:
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == "__main__":
    execute_migration()
