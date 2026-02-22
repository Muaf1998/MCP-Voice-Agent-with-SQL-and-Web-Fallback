import sqlite3
import os
from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("VoiceAgentDatabase")

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "staff.db")
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "schema.sql")

def init_db():
    """Initializes the database with the schema."""
    if not os.path.exists(DB_PATH):
        print("Initializing database...")
        conn = sqlite3.connect(DB_PATH)
        with open(SCHEMA_PATH, 'r') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
        print("Database initialized.")

# Initialize on import
init_db()

@mcp.tool()
def query_staff_schedule(name: str) -> str:
    """
    Query the database for a staff member's schedule.
    Use this tool when the user asks about someone's schedule or availability.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT role, schedule FROM staff WHERE name LIKE ?", (f"%{name}%",))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            role, schedule = result
            return f"{name} is a {role} and their schedule is: {schedule}"
        else:
            return "No scheduling information found for that staff member in the database."
    except Exception as e:
        return f"Error querying database: {str(e)}"

if __name__ == "__main__":
    # Start the MCP server when run directly
    mcp.run()
