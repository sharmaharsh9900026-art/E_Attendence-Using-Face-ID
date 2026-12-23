import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Harsh@1515",
        database="e_attendance",
        port=3306
    )

    return connection