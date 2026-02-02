import pyodbc
import os
import csv

# Database Connection Configuration
SERVER = "sql-bluecrux-lop-qa-we.database.windows.net"
DATABASE_TENANT = "sqldb-bluecrux-web-023"
USERNAME = "bluecrux"
PASSWORD = "XxEVk^#to7aWJbAAZGvMdCKEc"
DRIVER = "ODBC Driver 17 for SQL Server"

# Input/Output paths
STATEDEFINITIONS_CSV_INPUT_PATH = "state_definitions.csv"
OG_MISSION_NAME = "Release 25.6"
NEW_MISSION_NAME = "Release 25.6 Duplicate"

def connect_and_execute():
    # --- Step 1: Read and map state definitions from CSV ---
    state_definition_map = [] # List of dictionaries
    
    if not os.path.exists(STATEDEFINITIONS_CSV_INPUT_PATH):
        print(f"Error: CSV file '{STATEDEFINITIONS_CSV_INPUT_PATH}' not found.")
        return

    print(f"Reading state definitions from '{STATEDEFINITIONS_CSV_INPUT_PATH}'...")
    
    # Temporary dictionary for grouping
    # Key: StateDefinitionIdentifier, Value: {Identifier, OG_Id, NEW_Id}
    temp_map = {}

    with open(STATEDEFINITIONS_CSV_INPUT_PATH, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            identifier = row['StateDefinitionIdentifier']
            mission_name = row['MissionName']
            state_def_id = row['StateDefinitionId']

            if identifier not in temp_map:
                temp_map[identifier] = {
                    'StateDefinitionIdentifier': identifier,
                    'OG_StateDefinitionId': None,
                    'NEW_StateDefinitionId': None
                }
            
            if mission_name == OG_MISSION_NAME:
                temp_map[identifier]['OG_StateDefinitionId'] = state_def_id
            elif mission_name == NEW_MISSION_NAME:
                temp_map[identifier]['NEW_StateDefinitionId'] = state_def_id

    # Convert to list
    state_definition_map = list(temp_map.values())
    
    print(f"Mapped {len(state_definition_map)} unique StateDefinitionIdentifiers.")
    for item in state_definition_map:
        print(item)

    # Database connection logic (placeholder for future steps)
    conn_023 = None
    try:
        # DB Logic here if needed...
        pass
    except Exception as e:
        print(e)
    finally:
        if conn_023:
            conn_023.close()

if __name__ == "__main__":
    connect_and_execute()
