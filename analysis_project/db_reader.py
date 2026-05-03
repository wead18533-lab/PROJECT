import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "171876032@fwh",
    "database": "bilibili"
}

def get_conn():
    return mysql.connector.connect(**DB_CONFIG)