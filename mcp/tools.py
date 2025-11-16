"""MCP tools for database operations."""
import sqlite3
from typing import Optional, Dict, List, Any
from config import DB_PATH


def get_db_connection():
    """Create a database connection with row factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """Convert a SQLite row to a dictionary."""
    return {key: row[key] for key in row.keys()}


def get_customer(customer_id: int) -> Dict[str, Any]:
    """
    Retrieve a specific customer by ID.

    Args:
        customer_id: The unique ID of the customer

    Returns:
        Dict containing customer data or error message
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                'success': True,
                'customer': row_to_dict(row)
            }
        else:
            return {
                'success': False,
                'error': f'Customer with ID {customer_id} not found'
            }
    except Exception as e:
        return {
            'success': False,
            'error': f'Database error: {str(e)}'
        }


def list_customers(status: Optional[str] = None) -> Dict[str, Any]:
    """
    List all customers, optionally filtered by status.

    Args:
        status: Optional filter - 'active', 'disabled', or None for all

    Returns:
        Dict containing list of customers or error message
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        if status:
            if status not in ['active', 'disabled']:
                return {
                    'success': False,
                    'error': 'Status must be "active" or "disabled"'
                }
            cursor.execute('SELECT * FROM customers WHERE status = ? ORDER BY name', (status,))
        else:
            cursor.execute('SELECT * FROM customers ORDER BY name')

        rows = cursor.fetchall()
        conn.close()

        customers = [row_to_dict(row) for row in rows]

        return {
            'success': True,
            'count': len(customers),
            'customers': customers
        }
    except Exception as e:
        return {
            'success': False,
            'error': f'Database error: {str(e)}'
        }


def update_customer(customer_id: int, name: Optional[str] = None,
                   email: Optional[str] = None, phone: Optional[str] = None) -> Dict[str, Any]:
    """
    Update customer information.

    Args:
        customer_id: The unique ID of the customer to update
        name: New name (optional)
        email: New email (optional)
        phone: New phone (optional)

    Returns:
        Dict containing updated customer data or error message
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
        if not cursor.fetchone():
            conn.close()
            return {
                'success': False,
                'error': f'Customer with ID {customer_id} not found'
            }

        updates = []
        params = []

        if name is not None:
            updates.append('name = ?')
            params.append(name.strip())
        if email is not None:
            updates.append('email = ?')
            params.append(email)
        if phone is not None:
            updates.append('phone = ?')
            params.append(phone)

        if not updates:
            conn.close()
            return {
                'success': False,
                'error': 'No fields to update'
            }

        updates.append('updated_at = CURRENT_TIMESTAMP')
        params.append(customer_id)

        update_clause = ', '.join(updates)
        query = f'UPDATE customers SET {update_clause} WHERE id = ?'
        cursor.execute(query, params)
        conn.commit()

        cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
        row = cursor.fetchone()
        conn.close()

        return {
            'success': True,
            'message': f'Customer {customer_id} updated successfully',
            'customer': row_to_dict(row)
        }
    except Exception as e:
        return {
            'success': False,
            'error': f'Database error: {str(e)}'
        }


def create_ticket(customer_id: int, issue: str, priority: str = "medium") -> Dict[str, Any]:
    """
    Create a new ticket for a given customer.

    Args:
        customer_id: ID of the customer filing the ticket
        issue: Text describing the issue
        priority: 'high', 'medium', or 'low'

    Returns:
        Dict containing created ticket or error message
    """
    try:
        if priority not in ["high", "medium", "low"]:
            return {"success": False, "error": "Priority must be high, medium, or low"}

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM customers WHERE id = ?", (customer_id,))
        if not cursor.fetchone():
            conn.close()
            return {
                "success": False,
                "error": f"Customer with ID {customer_id} does not exist"
            }

        cursor.execute(
            """
            INSERT INTO tickets (customer_id, issue, priority)
            VALUES (?, ?, ?)
            """,
            (customer_id, issue.strip(), priority)
        )
        conn.commit()

        ticket_id = cursor.lastrowid

        cursor.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
        row = cursor.fetchone()
        conn.close()

        return {
            "success": True,
            "message": "Ticket created successfully",
            "ticket": row_to_dict(row)
        }

    except Exception as e:
        return {"success": False, "error": f"Database error: {str(e)}"}


def get_customer_history(customer_id: int) -> Dict[str, Any]:
    """
    Retrieve all tickets submitted by a specific customer.

    Args:
        customer_id: Customer's ID

    Returns:
        Dict containing the list of tickets or an error message
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        customer_row = cursor.fetchone()

        if not customer_row:
            conn.close()
            return {
                "success": False,
                "error": f"Customer with ID {customer_id} not found"
            }

        cursor.execute(
            """
            SELECT * FROM tickets
            WHERE customer_id = ?
            ORDER BY created_at DESC
            """,
            (customer_id,)
        )

        rows = cursor.fetchall()
        conn.close()

        tickets = [row_to_dict(r) for r in rows]

        return {
            "success": True,
            "customer": row_to_dict(customer_row),
            "ticket_count": len(tickets),
            "tickets": tickets
        }

    except Exception as e:
        return {"success": False, "error": f"Database error: {str(e)}"}

