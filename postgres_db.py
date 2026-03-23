import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="helloq",
    user="postgres",
    password="Yash@2022"
)

cursor = conn.cursor()