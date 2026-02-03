# Mission Data Migration Workflow

This project automates the migration and duplication of mission-related data (Column Templates and State Definitions) between missions in the Axon database.

## Prerequisites

- **Python 3.x** installed.
- **ODBC Driver 17 for SQL Server** installed.
- Python packages:
    ```bash
    pip install pyodbc python-dotenv
    ```

## Security

Database credentials are managed securely using environment variables.

1.  **Do not commit `.env`**: This file contains your actual secrets and is ignored by git.
2.  **Use `.env`**: Defines your local configuration.
    ```ini
    DB_SERVER=your_server
    DB_TENANT=your_tenant_db
    DB_GLOBAL=your_global_db
    DB_USERNAME=your_username
    DB_PASSWORD=your_password
    ```
3.  **Use `.env.example`**: A template to share with the team (contains no secrets).

## Workflow Overview

The process consists of three main Python scripts and one manual step:

1.  **Configuration** (`config.py`)
2.  **Data Setup** (`1_data_setup.py`)
3.  **Manual Filtering** (CSV adjustment)
4.  **Data Manipulation** (`2_data_manipulation.py`)
5.  **Data Persistence** (`3_data_persistence.py`)

---

## Step-by-Step Guide

### 1. Configuration (`config.py`)

Before running any scripts, ensure `config.py` is up to date.

*   **Database Credentials**: Update `SERVER`, `DATABASE_TENANT`, `USERNAME`, and `PASSWORD`.
*   **Mission Names**: Set `OG_MISSION_NAME` (Original) and `NEW_MISSION_NAME` (Target/Duplicate).
*   **Paths**: Ensure file paths for SQL scripts and CSVs are correct (default `./sql_fixed/`, `./csv_out/`, etc.).

### 2. Data Setup (`1_data_setup.py`)

This script extracts existing data for both the **Original** and **New** missions from the database.

*   **Action**: Run the script.
    ```bash
    python 1_data_setup.py
    ```
*   **What it does**:
    *   Connects to the tenant and global databases.
    *   Fetches `ColumnTemplateId`s linked to the `OG_MISSION_NAME`.
    *   Fetches `MissionId` for `NEW_MISSION_NAME`.
    *   Fetches `StateDefinition` mappings for both missions.
    *   Exports data to:
        *   `./csv_out/og_mission_column_templates.csv`
        *   `./csv_out/state_definitions.csv`

### 3. Manual Filtering

**Crucial Step**: You must manually select which Column Templates to migrate.

*   **Action**:
    1.  Open `./csv_out/og_mission_column_templates.csv`.
    2.  Review the content.
    3.  **Delete** the rows you do *not* want to migrate.
    4.  **Save** the file as `./csv_in/new_mission_column_templates.csv`.
        *   *Note: Ensure the file is saved in the `csv_in` folder with the exact name.*

### 4. Data Manipulation (`2_data_manipulation.py`)

This script performs the heavy lifting: table duplication and SQL generation.

*   **Action**: Run the script.
    ```bash
    python 2_data_manipulation.py
    ```
*   **What it does**:
    1.  Reads `state_definitions.csv`.
    2.  Reads the filtered `new_mission_column_templates.csv`.
    3.  **Duplicates State Tables**:
        *   For each mapped State Definition, it duplicates the underlying table `SIP.state_<OG_ID>` to `SIP.state_<NEW_ID>` in the database immediately.
        *   *Note: Skips if the target table already exists.*
    4.  **Generates INSERT SQL**:
        *   Reads `SI.CustomColumnValues` from the tenant DB for the matching `ColumnTemplateId`s.
        *   Generates a `INSERT` script (`./sql_dynamic/migration_script.sql`) to copy these values to the new mission.
        *   Handles `Key` column formatting and batches duplicate data to handle large tables.

### 5. Data Persistence (`3_data_persistence.py`)

This final script executes the generated SQL migration script.

*   **Action**: Run the script.
    ```bash
    python 3_data_persistence.py
    ```
*   **What it does**:
    *   Connects to the tenant database.
    *   Reads `./sql_dynamic/migration_script.sql`.
    *   Executes the SQL transaction.
    *   *Note: The SQL script includes Transaction control (BEGIN/COMMIT/ROLLBACK).*

---

## File Structure

*   `config.py`: Shared configuration constants.
*   `1_data_setup.py`: Extracts data to CSV.
*   `2_data_manipulation.py`: Duplicates tables and generates migration SQL.
*   `3_data_persistence.py`: Executes the migration SQL.
*   `check_schema.py`: Utility to verify database schema columns.
*   `sql_fixed/`: Directory for input SQL queries.
*   `csv_out/`: Directory for raw extracted CSVs.
*   `csv_in/`: Directory for manually filtered CSV inputs.
*   `sql_dynamic/`: Directory for the generated migration SQL script.
