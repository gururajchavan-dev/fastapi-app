from datetime import datetime
from app.db.session import get_connection
from app.utils.helpers import MODEL_MAPPING


def dynamic_upsert(model_name, records):

    if model_name not in MODEL_MAPPING:
        raise Exception("Invalid model name")

    table_name = MODEL_MAPPING[model_name]["table"]
    pk = MODEL_MAPPING[model_name]["pk"]

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    staging_table = f"stg_{model_name}_{timestamp}"

    conn = get_connection()
    cursor = conn.cursor()

    try:

        # 1️⃣ Create staging table
        cursor.execute(f"""
        CREATE TEMP TABLE {staging_table}
        (LIKE {table_name} INCLUDING ALL)
        """)

        # 2️⃣ Insert records into staging table
        for row in records:
            columns = row.keys()
            values = [row[col] for col in columns]

            col_string = ",".join(columns)
            placeholder = ",".join(["%s"] * len(values))

            cursor.execute(
                f"INSERT INTO {staging_table} ({col_string}) VALUES ({placeholder})",
                values
            )

        # 3️⃣ Perform Upsert
        cursor.execute(f"""
        INSERT INTO {table_name}
        SELECT * FROM {staging_table}
        WHERE {pk} = 0
        """)

        cursor.execute(f"""
        UPDATE {table_name} t
        SET
        name = s.name
        FROM {staging_table} s
        WHERE t.{pk} = s.{pk}
        AND s.{pk} <> 0
        """)

        conn.commit()

        return True

    except Exception as e:

        conn.rollback()
        raise Exception(str(e))

    finally:

        cursor.close()
        conn.close()