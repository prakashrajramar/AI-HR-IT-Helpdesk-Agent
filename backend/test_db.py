from database.db import get_connection, get_leave_balance


def main():

    with get_connection() as conn:
        print("Database connected successfully!")

        result = conn.execute(
            "SELECT current_database() AS database_name"
        ).fetchone()

        print("Database:", result["database_name"])

    employee_id = "E102"

    result = get_leave_balance(employee_id)

    if result:
        print("\nEmployee Leave Details")
        print("Employee ID:", result["employee_id"])
        print("Total Leaves:", result["total_leaves"])
        print("Used Leaves:", result["used_leaves"])
        print("Remaining Leaves:", result["remaining_leaves"])
    else:
        print("Employee not found")


if __name__ == "__main__":
    main()