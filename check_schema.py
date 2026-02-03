import pyodbc
import config

def check_schema():
    try:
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

        conn = pyodbc.connect(connection_string)
        # conn.add_output_converter(-155, lambda x: str(x)) # Not needed for checking column names

        cursor = conn.cursor()
        print(f"Checking schema for SI.CustomColumnValues in '{config.DATABASE_TENANT}'...")
        cursor.execute("SELECT TOP 1 * FROM SI.CustomColumnValues")
        columns = [desc[0] for desc in cursor.description]
        print(f"Columns: {columns}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

if __name__ == "__main__":
    check_schema()
