from .database import get_db_connection
import pandas as pd
import os
import logging
import tempfile


logging.basicConfig(level=logging.DEBUG)

def get_items(especificacion):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM items WHERE Especificacion LIKE ?"
    params = ('%' + especificacion + '%',)
    logging.debug(f"Executing query: {query} with params: {params}")
    cursor.execute(query, params)
    items = [dict(zip([column[0] for column in cursor.description], row)) for row in cursor.fetchall()]
    logging.debug(f"Found {len(items)} items for specification: {especificacion}")
    conn.close()
    return items

def check_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM items")
    count = cursor.fetchone()[0]
    logging.debug(f"Total items in database: {count}")
    cursor.execute("SELECT DISTINCT Especificacion FROM items")
    specs = [row[0] for row in cursor.fetchall()]
    logging.debug(f"Distinct specifications in database: {specs}")
    conn.close()
    return count, specs

def save_comment(folio, comment):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE items SET Comentarios = ? WHERE Folio = ?", (comment, folio))
    conn.commit()
    conn.close()
    return {"status": "success"}

def get_quantiles(folios):
    conn = get_db_connection()
    cursor = conn.cursor()
    placeholders = ','.join(['?' for _ in folios])
    cursor.execute(f"SELECT * FROM quantiles WHERE Folio IN ({placeholders})", folios)
    quantiles = [dict(q) for q in cursor.fetchall()]
    conn.close()
    return quantiles

def update_category(folio, category):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE items SET Categoria = ? WHERE Folio = ?", (category, folio))
    conn.commit()
    conn.close()
    return {"success": True}

def download_category(category):
    conn = get_db_connection()
    query = "SELECT * FROM items WHERE Categoria = ?"
    df = pd.read_sql_query(query, conn, params=(category,))
    conn.close()
    
    # Crear un archivo temporal
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
        df.to_excel(tmp.name, index=False, engine='openpyxl')
        return tmp.name