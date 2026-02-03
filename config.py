import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Using system environment variables or defaults.")

# Database Connection Configuration
SERVER = os.getenv("DB_SERVER", "sql-bluecrux-lop-qa-we.database.windows.net")
DATABASE_TENANT = os.getenv("DB_TENANT", "sqldb-bluecrux-web-023")
DATABASE_GLOBAL = os.getenv("DB_GLOBAL", "sqldb-bluecrux-web-global")
USERNAME = os.getenv("DB_USERNAME", "bluecrux")
PASSWORD = os.getenv("DB_PASSWORD", "")
DRIVER = "ODBC Driver 17 for SQL Server"

# SQL Script Paths
OG_MISSION_SQL_SCRIPT_PATH = "./sql_fixed/og_mission_script.sql"
NEW_MISSION_SQL_SCRIPT_PATH = "./sql_fixed/new_mission_script.sql"
STATEDEFINITIONS_SQL_SCRIPT_PATH = "./sql_fixed/state_definitions_script.sql"

# CSV Data Paths
OG_COLUMN_TEMPLATES_CSV_PATH = "./csv_out/og_mission_column_templates.csv"
STATEDEFINITIONS_CSV_PATH = "./csv_out/state_definitions.csv"
NEW_MISSION_COLUMN_TEMPLATES_CSV_PATH = "./csv_in/new_mission_column_templates.csv"

# Migration Output Path
MIGRATION_SCRIPT_PATH = "./sql_dynamic/migration_script.sql"

# Mission Configuration
OG_MISSION_NAME = "Release 25.6" # Step 5: set the correct OG mission name
NEW_MISSION_NAME = "Release 25.6 Duplicate" # Step 6: set the correct NEW mission name
