import sqlite3


def execute_sql(state):

    sql = state["sql"]

    print(f"\nExecuting SQL:\n{sql}")

    connection = sqlite3.connect("sales.db")
    cursor = connection.cursor()

    try:
        cursor.execute(sql)

        results = cursor.fetchall()

        print(f"SQL SUCCESS")
        print(f"Results: {results}")

        return {
            "result": str(results),
            "error": ""
        }

    except Exception as e:

        print(f"SQL ERROR: {e}")

        return {
            "result": "",
            "error": str(e)
        }

    finally:
        connection.close()

def get_database_schema():

    connection = sqlite3.connect("sales.db")
    cursor = connection.cursor()

    schema_parts = []

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    for (table_name,) in tables:

        schema_parts.append(f"\n{table_name}:")

        cursor.execute(f"PRAGMA table_info({table_name})")

        columns = cursor.fetchall()

        for column in columns:

            column_name = column[1]
            data_type = column[2]

            schema_parts.append(
                f"    {column_name} {data_type}"
            )

        # Discover foreign keys
        cursor.execute(
            f"PRAGMA foreign_key_list({table_name})"
        )

        foreign_keys = cursor.fetchall()

        for fk in foreign_keys:

            referenced_table = fk[2]
            source_column = fk[3]
            referenced_column = fk[4]

            schema_parts.append(
                f"    FK: {table_name}.{source_column}"
                f" -> {referenced_table}.{referenced_column}"
            )

    connection.close()

    return "\n".join(schema_parts)

if __name__ == "__main__":
    print(get_database_schema())