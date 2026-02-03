import pyodbc
import os
import csv
import config

def duplicate_table(conn, source_schema, source_table, target_schema, target_table):
    try:
        source_full_name = f"[{source_schema}].[{source_table}]"
        target_full_name = f"[{target_schema}].[{target_table}]"

        print(f"Duplicating table {source_full_name} to {target_full_name}...")

        with conn.cursor() as cursor:
            # Check if target table already exists
            check_query = f"SELECT OBJECT_ID('{target_full_name}')"
            cursor.execute(check_query)
            if cursor.fetchone()[0]:
                print(f"Target table {target_full_name} already exists. Skipping duplication.")
                return

            # Execute SELECT INTO to create table and copy data
            copy_query = f"SELECT * INTO {target_full_name} FROM {source_full_name}"
            cursor.execute(copy_query)
            
            # Get row count of new table
            cursor.execute(f"SELECT COUNT(*) FROM {target_full_name}")
            row_count = cursor.fetchone()[0]
            
            print(f"Table duplicated successfully. {row_count} rows copied.")
            
    except Exception as e:
        print(f"Error duplicating table: {e}")

def connect_and_execute():
    # --- Step 1: Read and map state definitions from CSV ---
    state_definition_map = [] # List of dictionaries
    
    if not os.path.exists(config.STATEDEFINITIONS_CSV_PATH):
        print(f"Error: CSV file '{config.STATEDEFINITIONS_CSV_PATH}' not found.")
        return

    print(f"Reading state definitions from '{config.STATEDEFINITIONS_CSV_PATH}'...")
    
    # Temporary dictionary for grouping
    # Key: StateDefinitionIdentifier, Value: {Identifier, OG_Id, NEW_Id}
    temp_map = {}

    with open(config.STATEDEFINITIONS_CSV_PATH, 'r', encoding='utf-8') as csvfile:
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
            
            if mission_name == config.OG_MISSION_NAME:
                temp_map[identifier]['OG_StateDefinitionId'] = state_def_id
            elif mission_name == config.NEW_MISSION_NAME:
                temp_map[identifier]['NEW_StateDefinitionId'] = state_def_id

    # Convert to list
    state_definition_map = list(temp_map.values())
    
    print(f"Mapped {len(state_definition_map)} unique StateDefinitionIdentifiers.")
    for item in state_definition_map:
        print(item)

    # --- Step 2: Read ColumnTemplateIds from CSV into a set ---
    column_template_ids = set()
    new_mission_id = 0
    
    if not os.path.exists(config.NEW_MISSION_COLUMN_TEMPLATES_CSV_PATH):
        print(f"Error: CSV file '{config.NEW_MISSION_COLUMN_TEMPLATES_CSV_PATH}' not found.")
        return

    print(f"Reading column templates from '{config.NEW_MISSION_COLUMN_TEMPLATES_CSV_PATH}'...")
    
    with open(config.NEW_MISSION_COLUMN_TEMPLATES_CSV_PATH, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Check if ColumnTemplateId exists in the row and is not empty
            if 'ColumnTemplateId' in row and row['ColumnTemplateId']:
                column_template_ids.add(row['ColumnTemplateId'])
            if 'NEW_MissionId' in row and row['NEW_MissionId']:
                new_mission_id = int(row['NEW_MissionId'])
    
    print(f"Loaded {len(column_template_ids)} unique ColumnTemplateIds.")

    # --- Step 3: Connect to Tenant DB duplicate state tables and Generate INSERT Statements ---
    conn_023 = None
    
    try:
        conn_str_023 = (
            f"Driver={config.DRIVER};"
            f"Server=tcp:{config.SERVER},1433;"
            f"Database={config.DATABASE_TENANT};"
            f"Uid={config.USERNAME};"
            f"Pwd={config.PASSWORD};"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
            "Connection Timeout=30;"
        )
        print(f"Connecting to tenant database '{config.DATABASE_TENANT}'...")
        conn_023 = pyodbc.connect(conn_str_023)
        print("Connected to tenant database.")

        cursor = conn_023.cursor()
        
        # Prepare dynamic SQL for filtering by matching ColumnId
        if not column_template_ids:
            print("No ColumnTemplateIds found. Skipping data fetch.")
            return

        output_sql_path = config.MIGRATION_SCRIPT_PATH
        print(f"Opening output file '{output_sql_path}' for writing...")
        
        with open(output_sql_path, "w", encoding="utf-8") as f:
            f.write("BEGIN TRANSACTION;\n")
            f.write("BEGIN TRY\n")
            
            print(f"Generating INSERT statements for {len(state_definition_map)} state definitions...")

            for mapping in state_definition_map:
                og_id = mapping['OG_StateDefinitionId']
                new_id = mapping['NEW_StateDefinitionId']
                
                if not og_id or not new_id:
                    print(f"Skipping mapping {mapping['StateDefinitionIdentifier']} due to missing IDs.")
                    continue

                # Duplicate table logic
                source_table_name = f"state_{og_id.replace('-', '').lower()}"
                target_table_name = f"state_{new_id.replace('-', '').lower()}"
                
                duplicate_table(conn_023, "SIP", source_table_name, "SIP", target_table_name)

                # Fetch rows from SI.CustomColumnValues
                col_ids_str = ",".join(column_template_ids)
                
                query = f"SELECT * FROM SI.CustomColumnValues WHERE StateDefinitionId = ? AND ColumnId IN ({col_ids_str})"
                
                # Handling large result sets in batches
                BATCH_SIZE = 1000
                cursor.execute(query, og_id)
                
                while True:
                    rows = cursor.fetchmany(BATCH_SIZE)
                    if not rows:
                        break
                        
                    columns = [column[0] for column in cursor.description]
                    
                    for row in rows:
                        cols_to_insert = []
                        vals_to_insert = []
                        
                        for col_name, val in zip(columns, row):
                            if col_name == 'Key':
                                cols_to_insert.append("[Key]")
                                vals_to_insert.append(str(val))
                            elif col_name == 'StateDefinitionId':
                                cols_to_insert.append(col_name)
                                vals_to_insert.append(f"'{new_id}'")
                            elif col_name == 'MissionId':
                                cols_to_insert.append(col_name)
                                vals_to_insert.append(str(new_mission_id))
                            else:
                                cols_to_insert.append(col_name)
                                if val is None:
                                    vals_to_insert.append("NULL")
                                elif isinstance(val, str):
                                    vals_to_insert.append(f"'{val.replace("'", "''")}'") 
                                elif isinstance(val, bool):
                                    vals_to_insert.append('1' if val else '0')
                                else:
                                    vals_to_insert.append(str(val))

                        col_list = ", ".join(cols_to_insert)
                        val_list = ", ".join(vals_to_insert)
                        
                        f.write(f"    INSERT INTO SI.CustomColumnValues ({col_list}) VALUES ({val_list});\n")

            f.write("    COMMIT TRANSACTION;\n")
            f.write("    PRINT 'Transaction committed successfully.';\n")
            f.write("END TRY\n")
            f.write("BEGIN CATCH\n")
            f.write("    ROLLBACK TRANSACTION;\n")
            f.write("    PRINT 'Error occurred. Transaction rolled back.';\n")
            f.write("    PRINT ERROR_MESSAGE();\n")
            f.write("END CATCH\n")
        
        print(f"Generated INSERT statements. Saved to '{output_sql_path}'.")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn_023:
            conn_023.close()


if __name__ == "__main__":
    connect_and_execute()
