import os
import sqlite3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Customer-Service-Support-Server")

# Compute database path
DB_PATH = r"d:\AntiGravity\Project\CustomerSupportAgent\customer_support.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@mcp.tool()
def search_incidents(query: str, limit: int = 5) -> list[dict]:
    """Search the customer support database for historical tickets matching a query.
    This helps find similar incidents and their resolutions.
    
    Args:
        query (str): Search term (e.g. 'network', 'login', 'billing', 'crash').
        limit (int): Maximum number of records to return.
    """
    conn = get_connection()
    cursor = conn.cursor()
    sql = """
        SELECT ticket_id, category, issue_description, resolution_notes, priority, status 
        FROM tickets 
        WHERE issue_description LIKE ? OR category LIKE ? OR product LIKE ?
        LIMIT ?
    """
    like_query = f"%{query}%"
    cursor.execute(sql, (like_query, like_query, like_query, limit))
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

@mcp.tool()
def create_ticket(
    customer_name: str, 
    customer_email: str, 
    product: str, 
    category: str, 
    issue_description: str, 
    priority: str = "Medium"
) -> dict:
    """Create a new customer support ticket in the database.
    
    Args:
        customer_name (str): Customer's name.
        customer_email (str): Customer's email.
        product (str): Product name associated with the ticket.
        category (str): Ticket category (e.g. billing, technical, etc.).
        issue_description (str): Description of the customer's issue.
        priority (str): Priority of the ticket (Low, Medium, High, Critical).
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get the max current ticket ID to generate the next one
    cursor.execute("SELECT MAX(ticket_id) FROM tickets")
    max_id = cursor.fetchone()[0]
    next_id = (max_id or 0) + 1
    
    sql = """
        INSERT INTO tickets (
            ticket_id, customer_name, customer_email, product, category, 
            issue_description, priority, status, ticket_created_date
        ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Open', datetime('now'))
    """
    cursor.execute(sql, (next_id, customer_name, customer_email, product, category, issue_description, priority))
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "ticket_id": next_id,
        "message": f"Ticket created successfully with ID {next_id}."
    }

@mcp.tool()
def update_ticket_status(ticket_id: int, status: str) -> dict:
    """Update the status of an existing ticket in the database.
    
    Args:
        ticket_id (int): The ID of the ticket.
        status (str): The new status (e.g., 'Open', 'Closed', 'Resolved').
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if ticket exists
    cursor.execute("SELECT ticket_id FROM tickets WHERE ticket_id = ?", (ticket_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return {"status": "error", "message": f"Ticket with ID {ticket_id} not found."}
        
    cursor.execute("""
        UPDATE tickets 
        SET status = ?, ticket_resolved_date = datetime('now') 
        WHERE ticket_id = ?
    """, (status, ticket_id))
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "ticket_id": ticket_id,
        "message": f"Ticket {ticket_id} status updated to {status}."
    }

@mcp.tool()
def get_open_incidents(limit: int = 10) -> list[dict]:
    """Retrieve open support incidents from the database.
    
    Args:
        limit (int): Maximum number of open incidents to retrieve.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ticket_id, customer_name, product, category, issue_description, priority, status 
        FROM tickets 
        WHERE status = 'Open' 
        ORDER BY ticket_id DESC 
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@mcp.tool()
def get_top_critical_incidents(limit: int = 10) -> list[dict]:
    """Retrieve top critical priority support incidents from the database.
    
    Args:
        limit (int): Maximum number of critical incidents to retrieve.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ticket_id, customer_name, product, category, issue_description, priority, status 
        FROM tickets 
        WHERE priority = 'Critical' 
        ORDER BY ticket_id DESC 
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@mcp.tool()
def get_ticket_by_id(ticket_id: int) -> dict:
    """Retrieve detailed information of a single support ticket by its ID.
    
    Args:
        ticket_id (int): The unique ID of the ticket.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ticket_id, customer_name, customer_email, product, category, issue_description, priority, status, ticket_created_date, ticket_resolved_date
        FROM tickets 
        WHERE ticket_id = ?
    """, (ticket_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return {"status": "error", "message": f"Ticket with ID {ticket_id} not found."}

if __name__ == "__main__":
    mcp.run()
