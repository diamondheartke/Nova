import sqlite3

from settings import history_file

class MemoryManagement:
    def __init__(self):
        self.db = sqlite3.connect(history_file)
        self.c = self.db.cursor()

    def create_tables(self):
        self.c.execute("""CREATE TABLE user""")