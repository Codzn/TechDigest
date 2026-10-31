import sqlite3

connection = sqlite3.connect("data/techdigest.db")
cursor = connection.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall() #? Allow to get all the line of a result after a sql query
print(tables)
cursor.execute("PRAGMA table_info(articles)")
print(cursor.fetchall())
connection.close