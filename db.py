import psycopg2

try:
    conn = psycopg2.connect(
        host="localhost",
        database="resume_screening",
        user="postgres",
        password="afvan@123",
        port="5432"
    )

    print("✅ PostgreSQL Connected Successfully!")

    conn.close()

except Exception as e:
    print("❌ Error:", e)