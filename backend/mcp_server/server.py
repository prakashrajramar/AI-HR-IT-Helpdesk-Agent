from mcp.server.fastmcp import FastMCP
from database.db import get_leave_balance

mcp = FastMCP("AssistIQ-Helpdesk")


@mcp.tool()
def check_leave_balance(employee_id: str) -> dict:
    """
    Retrieve the remaining leave balance
    for an employee using their employee ID.
    """

    employee_id = employee_id.strip().upper()

    # Restrict this demo to employee E102
    if employee_id != "E102":
        return {
            "error": "Access denied for this employee."
        }

    result = get_leave_balance(employee_id)

    if not result:
        return {
            "error": "Employee not found"
        }

    return {
        "employee_id": result["employee_id"],
        "total_leaves": result["total_leaves"],
        "used_leaves": result["used_leaves"],
        "remaining_leaves": result["remaining_leaves"]
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")