import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="fertilizer_db"
)

cursor = conn.cursor(dictionary=True)