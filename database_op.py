import sqlite3

# Connect to the database
conn = sqlite3.connect("D:\\MyDB\\2_Programs\\PG_003\\data\\records.db")
cursor = conn.cursor()

# Delete the table
table_name = "REC_2023_09_22_0000.tif"
cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`")

# Commit changes and close connection
conn.commit()
conn.close()

print(f"Table '{table_name}' deleted from database!")
