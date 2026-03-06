import psycopg2

def get_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="testdb",
        user="postgres",
        password="postgres"
    )
    return conn