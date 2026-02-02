import pyodbc
import os

# Database Connection Configuration
# Please update these values with your actual database connection details
SERVER = "your_server.database.windows.net"
DATABASE = "Axon"
USERNAME = "your_username"
PASSWORD = "your_password"
DRIVER = "{ODBC Driver 17 for SQL Server}"

# Path to the SQL script file
SQL_SCRIPT_PATH = "script.sql"

def connect_and_execute():
    conn = None
    try:
        # Construct connection string
        connection_string = (
            f"Driver={DRIVER};"
            f"Server=tcp:{SERVER},1433;"
            f"Database={DATABASE};"
            f"Uid={USERNAME};"
            f"Pwd={PASSWORD};"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
            "Connection Timeout=30;"
        )

        # Connect to the database
        print(f"Connecting to database '{DATABASE}' on server '{SERVER}'...")
        conn = pyodbc.connect(connection_string)
        print("Connection established.")

        # Read the SQL script
        if not os.path.exists(SQL_SCRIPT_PATH):
            print(f"Error: SQL script file '{SQL_SCRIPT_PATH}' not found.")
            return

        with open(SQL_SCRIPT_PATH, 'r') as file:
            sql_script = file.read()

        # Execute the SQL script
        with conn.cursor() as cursor:
            print(f"Executing script from '{SQL_SCRIPT_PATH}'...")

            # Azure SQL / SQL Server often handles multiple statements better if executed individually
            # or if the script is simple. For complex scripts with GO statements, parsing might be needed.
            # Here we assume standard SQL.
            cursor.execute(sql_script)

            # If the script returns results (e.g., SELECT), you might want to fetch them
            # while cursor.nextset():
            #    pass
            # rows = cursor.fetchall()
            # for row in rows:
            #     print(row)

        # Commit the transaction
        conn.commit()
        print("Script executed successfully.")

    except (Exception, pyodbc.Error) as error:
        print(f"Error: {error}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == "__main__":
    connect_and_execute()
