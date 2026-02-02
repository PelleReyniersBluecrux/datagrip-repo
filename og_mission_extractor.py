import pyodbc
import os
import csv

# Database Connection Configuration
# Please update these values with your actual database connection details
SERVER = "sql-bluecrux-lop-qa-we.database.windows.net"
DATABASE_TENANT = "sqldb-bluecrux-web-023"
DATABASE_GLOBAL = "sqldb-bluecrux-web-global"
USERNAME = "bluecrux"
PASSWORD = "XxEVk^#to7aWJbAAZGvMdCKEc"
DRIVER = "ODBC Driver 17 for SQL Server"

# Path to the SQL script file and output CSV
OG_MISSION_SQL_SCRIPT_PATH = "og_mission_script.sql"
NEW_MISSION_SQL_SCRIPT_PATH = "new_mission_script.sql"
STATEDEFINITIONS_SQL_SCRIPT_PATH = "state_definitions_script.sql"
OG_COLUMN_TEMPLATES_CSV_OUTPUT_PATH = "og_mission_column_templates.csv"

STATEDEFINITIONS_CSV_OUTPUT_PATH = "state_definitions.csv"
OG_MISSION_NAME = "Release 25.6"
NEW_MISSION_NAME = "Release 25.6 Duplicate"

def connect_and_execute():
    conn_023 = None
    conn_global = None
    column_template_rows = []
    mission_rows = []
    og_state_definition_rows = []
    new_state_definition_rows = []
    
    try:
        # --- Step 1: Connect to Mission DB (023) and fetch mission data ---
        conn_str_023 = (
            f"Driver={DRIVER};"
            f"Server=tcp:{SERVER},1433;"
            f"Database={DATABASE_TENANT};"
            f"Uid={USERNAME};"
            f"Pwd={PASSWORD};"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
            "Connection Timeout=30;"
        )
        print(f"Connecting to mission database '{DATABASE_TENANT}'...")
        conn_023 = pyodbc.connect(conn_str_023)
        # Handle datetimeoffset (-155) by converting to string
        conn_023.add_output_converter(-155, lambda x: str(x))
        print("Connected to mission database.")

        if not os.path.exists(OG_MISSION_SQL_SCRIPT_PATH):
            print(f"Error: SQL script file '{OG_MISSION_SQL_SCRIPT_PATH}' not found.")
            return

        with open(OG_MISSION_SQL_SCRIPT_PATH, 'r') as file:
            sql_script = file.read()

        print(f"Executing script '{OG_MISSION_SQL_SCRIPT_PATH}' with MissionName='{OG_MISSION_NAME}'...")
        with conn_023.cursor() as cursor:
            cursor.execute(sql_script, OG_MISSION_NAME)
            column_template_rows = cursor.fetchall()  # Each row: (MissionName, ColumnTemplateId)

        if not column_template_rows:
            print(f"No column templates found, linked to mission: '{OG_MISSION_NAME}'.")
            return

        print(f"Fetched {len(column_template_rows)} column template rows for mission '{OG_MISSION_NAME}'.")

        # Extract unique ColumnTemplateIds
        template_ids = set(row.ColumnTemplateId for row in column_template_rows)
        print(f"Found {len(template_ids)} unique ColumnTemplateIds.")

        # --- Step 2: Fetch new mission data ---

        if not os.path.exists(NEW_MISSION_SQL_SCRIPT_PATH):
            print(f"Error: SQL script file '{NEW_MISSION_SQL_SCRIPT_PATH}' not found.")
            return

        with open(NEW_MISSION_SQL_SCRIPT_PATH, 'r') as file:
            sql_script = file.read()

        print(f"Executing script '{NEW_MISSION_SQL_SCRIPT_PATH}' with MissionName='{NEW_MISSION_NAME}'...")
        with conn_023.cursor() as cursor:
            cursor.execute(sql_script, NEW_MISSION_NAME)
            mission_rows = cursor.fetchall()  # Each row: (MissionName, MissionId)

        if not mission_rows:
            print(f"New mission not found: '{NEW_MISSION_NAME}'.")
            return

        print(f"Fetched {len(mission_rows)} missions for mission '{NEW_MISSION_NAME}'.")
        new_mission_id = mission_rows[0].MissionId


        # --- Step 3: Fetch StateDefiniotn data ---
        if not os.path.exists(STATEDEFINITIONS_SQL_SCRIPT_PATH):
            print(f"Error: SQL script file '{STATEDEFINITIONS_SQL_SCRIPT_PATH}' not found.")
            return

        with open(STATEDEFINITIONS_SQL_SCRIPT_PATH, 'r') as file:
            sql_script = file.read()

        print(f"Executing script '{STATEDEFINITIONS_SQL_SCRIPT_PATH}' with MissionName='{OG_MISSION_NAME}'...")
        with conn_023.cursor() as cursor:
            cursor.execute(sql_script, OG_MISSION_NAME)
            og_state_definition_rows = cursor.fetchall()  

        if not og_state_definition_rows:
            print(f"No state definitions found, linked to mission: '{OG_MISSION_NAME}'.")
            return

        print(f"Fetched {len(og_state_definition_rows)} state definition rows for mission '{OG_MISSION_NAME}'.")

        print(f"Executing script '{STATEDEFINITIONS_SQL_SCRIPT_PATH}' with MissionName='{NEW_MISSION_NAME}'...")
        with conn_023.cursor() as cursor:
            cursor.execute(sql_script, NEW_MISSION_NAME)
            new_state_definition_rows = cursor.fetchall()  

        if not new_state_definition_rows:
            print(f"No state definitions found, linked to mission: '{NEW_MISSION_NAME}'.")
            return

        print(f"Fetched {len(new_state_definition_rows)} state definition rows for mission '{NEW_MISSION_NAME}'.")
        

        # --- Step 4: Connect to Global DB and fetch Template Names ---
        template_names = {} # Map Id -> Name
        template_types = {} # Map Id -> Type

        if template_ids:
            # We assume the credentials are the same for global DB
            DATABASE_GLOBAL = "sqldb-bluecrux-web-global"
            conn_str_global = (
                f"Driver={DRIVER};"
                f"Server=tcp:{SERVER},1433;"
                f"Database={DATABASE_GLOBAL};"
                f"Uid={USERNAME};"
                f"Pwd={PASSWORD};"
                "Encrypt=yes;"
                "TrustServerCertificate=no;"
                "Connection Timeout=30;"
            )
            
            print(f"Connecting to global database '{DATABASE_GLOBAL}'...")
            conn_global = pyodbc.connect(conn_str_global)
            print("Connected to global database.")

            # Dynamic query for IDs
            ids_placeholder = ','.join('?' for _ in template_ids)
            query_global = f"SELECT Id, Name, Type FROM T.ColumnTemplates WHERE Id IN ({ids_placeholder}) AND Type <> 'CALCULATED'"
            
            with conn_global.cursor() as cursor:
                cursor.execute(query_global, list(template_ids))
                global_rows = cursor.fetchall()
                for row in global_rows:
                    template_names[row.Id] = row.Name
                    template_types[row.Id] = row.Type
            
            print(f"Fetched names for {len(template_names)} templates.")

        # --- Step 5: Merge and Write to CSVs ---
        print("Merging data and writing to CSV...")
        with open(OG_COLUMN_TEMPLATES_CSV_OUTPUT_PATH, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Header: from SQL (MissionName, ColumnTemplateId)
            header = ["OG_MissionName","OG_MissionId","NEW_MissionName","NEW_MissionId", "ColumnTemplateId", "ColumnTemplateName"]
            writer.writerow(header)

            for row in column_template_rows:
                og_mission_name = row.MissionName
                og_mission_id = row.MissionId
                new_mission_name = NEW_MISSION_NAME
                new_mission_id = new_mission_id
                template_id = row.ColumnTemplateId
                template_name = template_names.get(template_id, "Unknown")
                
                writer.writerow([og_mission_name, og_mission_id, new_mission_name, new_mission_id, template_id, template_name])
        
        print(f"Results saved to '{OG_COLUMN_TEMPLATES_CSV_OUTPUT_PATH}'.")

        with open(STATEDEFINITIONS_CSV_OUTPUT_PATH, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Header: from SQL (MissionName, MissionId, StateDefinitionId, StateDefinitionIdentifier)
            header = ["MissionName", "MissionId", "StateDefinitionId", "StateDefinitionIdentifier"]
            writer.writerow(header)

            for row in og_state_definition_rows:
                mission_name = row.MissionName
                mission_id = row.MissionId
                state_definition_id = row.StateDefinitionId
                state_definition_identifier = row.StateDefinitionIdentifier
                
                writer.writerow([mission_name, mission_id, state_definition_id, state_definition_identifier])
                
            for row in new_state_definition_rows:
                mission_name = row.MissionName
                mission_id = row.MissionId
                state_definition_id = row.StateDefinitionId
                state_definition_identifier = row.StateDefinitionIdentifier
                
                writer.writerow([mission_name, mission_id, state_definition_id, state_definition_identifier])

        print(f"Results saved to '{STATEDEFINITIONS_CSV_OUTPUT_PATH}'.")

    except (Exception, pyodbc.Error) as error:
        print(f"Error: {error}")
    finally:
        if conn_023:
            conn_023.close()
        if conn_global:
            conn_global.close()
        print("Database connections closed.")

if __name__ == "__main__":
    connect_and_execute()
