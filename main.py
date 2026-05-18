# VeriPatch Autonomous Asset Entry Base

import sqlite3
from typing import Any, Dict, List, Tuple

# Database connection utility
def get_db_connection(db_path: str = "veripatch.db") -> sqlite3.Connection:
    """
    Establish a connection to the SQLite database.
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# Secure function to insert a new asset entry
def add_asset_entry(conn: sqlite3.Connection, asset_data: Dict[str, Any]) -> int:
    """
    Insert a new asset into the assets table using parameterized queries
    to prevent SQL injection.

    Parameters:
        conn (sqlite3.Connection): Active database connection.
        asset_data (dict): Mapping of column names to values.

    Returns:
        int: The ID of the newly inserted asset record.
    """
    required_fields = ["name", "type", "owner", "location", "status"]
    missing = [field for field in required_fields if field not in asset_data]
    if missing:
        raise ValueError(f"Missing required asset fields: {', '.join(missing)}")

    sql = """
        INSERT INTO assets (name, type, owner, location, status)
        VALUES (:name, :type, :owner, :location, :status)
    """
    cursor = conn.cursor()
    cursor.execute(sql, {
        "name": asset_data["name"],
        "type": asset_data["type"],
        "owner": asset_data["owner"],
        "location": asset_data["location"],
        "status": asset_data["status"]
    })
    conn.commit()
    return cursor.lastrowid

# Secure function to query assets based on filters
def query_assets(conn: sqlite3.Connection, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """
    Retrieve assets matching optional filter criteria using parameterized queries.

    Parameters:
        conn (sqlite3.Connection): Active database connection.
        filters (dict, optional): Column-value pairs to filter results.

    Returns:
        list[dict]: List of assets represented as dictionaries.
    """
    base_sql = "SELECT id, name, type, owner, location, status FROM assets"
    params: Tuple = ()
    if filters:
        where_clauses = []
        for key, value in filters.items():
            where_clauses.append(f"{key} = ?")
            params += (value,)
        where_statement = " AND ".join(where_clauses)
        sql = f"{base_sql} WHERE {where_statement}"
    else:
        sql = base_sql

    cursor = conn.cursor()
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

# Example usage (can be removed or adapted in production)
if __name__ == "__main__":
    connection = get_db_connection()
    try:
        # Example asset insertion
        new_asset = {
            "name": "Router-01",
            "type": "Network",
            "owner": "OpsTeam",
            "location": "DataCenter-1",
            "status": "Active"
        }
        asset_id = add_asset_entry(connection, new_asset)
        print(f"Inserted asset with ID: {asset_id}")

        # Example query
        active_assets = query_assets(connection, {"status": "Active"})
        print(f"Active assets: {active_assets}")
    finally:
        connection.close()