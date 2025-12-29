import sqlite3
import os
from flask import current_app

def get_db_connection():
    """Get a database connection"""
    conn = sqlite3.connect('instance/bansos.db')
    conn.row_factory = sqlite3.Row  # This allows us to access columns by name
    return conn

def init_db():
    """Initialize the database with schema"""
    with get_db_connection() as conn:
        # Read and execute the schema SQL
        with open('sql/schema.sql', 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        conn.executescript(schema_sql)
        conn.commit()

def execute_sql_file(sql_file_path, params=None):
    """Execute a SQL file with optional parameters"""
    with get_db_connection() as conn:
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql = f.read()
        
        if params:
            result = conn.execute(sql, params)
        else:
            result = conn.execute(sql)
        
        conn.commit()
        return result

def fetch_one_sql_file(sql_file_path, params=None):
    """Execute a SQL file and fetch one result with optional parameters"""
    with get_db_connection() as conn:
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql = f.read()
        
        if params:
            result = conn.execute(sql, params).fetchone()
        else:
            result = conn.execute(sql).fetchone()
        
        return result

def fetch_all_sql_file(sql_file_path, params=None):
    """Execute a SQL file and fetch all results with optional parameters"""
    with get_db_connection() as conn:
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql = f.read()
        
        if params:
            result = conn.execute(sql, params).fetchall()
        else:
            result = conn.execute(sql).fetchall()
        
        return result