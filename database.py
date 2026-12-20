"""Работа с локальной базой данных SQLite."""
import sqlite3
from datetime import datetime

DB_NAME = 'it_department.db'

def connect():
    return sqlite3.connect(DB_NAME)

def init_db():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, author TEXT NOT NULL, subject TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Новая', created TEXT NOT NULL)''')
        db.execute('''CREATE TABLE IF NOT EXISTS equipment (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, inventory TEXT NOT NULL UNIQUE, responsible TEXT, state TEXT NOT NULL)''')

def add_ticket(author, subject, priority):
    with connect() as db:
        db.execute('INSERT INTO tickets(author,subject,priority,status,created) VALUES(?,?,?,?,?)', (author,subject,priority,'Новая',datetime.now().strftime('%d.%m.%Y %H:%M')))

def get_tickets():
    with connect() as db:
        return db.execute('SELECT id,author,subject,priority,status,created FROM tickets ORDER BY id DESC').fetchall()

def update_ticket_status(ticket_id, status):
    with connect() as db:
        db.execute('UPDATE tickets SET status=? WHERE id=?',(status,ticket_id))

def add_equipment(name, inventory, responsible, state):
    with connect() as db:
        db.execute('INSERT INTO equipment(name,inventory,responsible,state) VALUES(?,?,?,?)',(name,inventory,responsible,state))

def get_equipment():
    with connect() as db:
        return db.execute('SELECT id,name,inventory,responsible,state FROM equipment ORDER BY id DESC').fetchall()
