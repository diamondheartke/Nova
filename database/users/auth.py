import sqlite3
import os
#import matplotlib.pylt as pylt

#print(sqlite3)
    
class Authentication:
    def __init__(self, db='database/users/data.db'):
        self.db = db
        self.conn = sqlite3.connect(db)
        self.c = self.conn.cursor()
        self.db_dir = 'database/users'

    def initialise_database(self):
        os.makedirs(self.db_dir, exist_ok=True)
        try:
            self.c.execute('''
                CREATE TABLE users(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password TEXT
                )''')
            print("Table \'users\' created")
        except sqlite3.OperationalError as e:
            print("Error creating \'users\' table:", e)

    def insert(self, username, password):
        try:
            self.c.execute('''INSERT INTO users(username, password)
                VALUES(?, ?)''', (username, password))
            print("Inserted data.....")
            self.conn.commit()
        except Exception as e:
            print("Error inserting data:", e)
        
    def verify(self, username, password):
        pass

    def display_data(self):
        q = """
            SELECT id, username, password
            FROM users
            WHERE username NOT NULL
            ORDER by id
    """
        schema_res = self.c.execute(q)
        return schema_res.fetchall()

    def mainloop(self):
        print("Insert data: username, password (\'q\' to quit)")

        while True:
            user = input("Username: ")
            if "q" in user:
                break
            password = input("Passwords: ")
            if "q" in password:
                break
            self.insert(user, password)
        
if __name__ == '__main__':
    auth = Authentication()
    auth.initialise_database()
    auth.mainloop()

    database_data = auth.display_data()
    print(database_data)

