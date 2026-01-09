import sqlite3
import pandas as pd
import csv
import logging
from pathlib import Path
import os
import sys

# Añadir el directorio raíz al Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DATABASE, ITEMS_CSV, QUANTILES_CSV

import chardet

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Eliminar las tablas existentes si existen
    cursor.execute('DROP TABLE IF EXISTS items')
    cursor.execute('DROP TABLE IF EXISTS quantiles')
    
    # Crear la tabla items
    cursor.execute('''
        CREATE TABLE items (
            Folio TEXT PRIMARY KEY,
            Año INTEGER,
            Fase TEXT,
            Materia TEXT,
            Evaluacion TEXT,
            Item_ID TEXT,
            Clave TEXT,
            Dificultad REAL,
            "Discrim-SRpbis" REAL,
            a REAL,
            b REAL,
            Flags TEXT,
            Prueba TEXT,
            Pilotaje_Version INTEGER,
            Pilotaje_Orden INTEGER,
            Especificacion TEXT,
            n INTEGER,
            Ancla TEXT,
            Categoria TEXT,
            Comentarios TEXT
        )
    ''')
    
    # Crear la tabla quantiles
    cursor.execute('''
        CREATE TABLE quantiles (
            Folio TEXT,
            Opcion TEXT,
            Superior INTEGER,
            "Medio-Superior" INTEGER,
            "Medio-Inferior" INTEGER,
            "Grupo-Inferior" INTEGER,
            FOREIGN KEY (Folio) REFERENCES items(Folio)
        )
    ''')
    
    # Verificar la estructura de las tablas
    cursor.execute("PRAGMA table_info(items)")
    items_columns = [column[1] for column in cursor.fetchall()]
    logging.info(f"Columnas en la tabla items: {items_columns}")
    
    cursor.execute("PRAGMA table_info(quantiles)")
    quantiles_columns = [column[1] for column in cursor.fetchall()]
    logging.info(f"Columnas en la tabla quantiles: {quantiles_columns}")
    
    conn.commit()
    conn.close()
    logging.info("Base de datos inicializada correctamente.")

def load_data():
    items_df = pd.read_csv(ITEMS_CSV)
    quantiles_df = pd.read_csv(QUANTILES_CSV)
    
    conn = get_db_connection()
    items_df.to_sql('items', conn, if_exists='replace', index=False)
    quantiles_df.to_sql('quantiles', conn, if_exists='replace', index=False)
    conn.close()

def check_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM items")
    count = cursor.fetchone()[0]
    cursor.execute("SELECT DISTINCT Especificacion FROM items")
    specs = [row[0] for row in cursor.fetchall()]
    conn.close()
    logging.info(f"Total items in database: {count}")
    logging.info(f"Distinct specifications: {specs}")
    return count, specs

def load_data_from_csv():
    logging.info("Iniciando carga de datos desde CSV...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Ruta a los archivos CSV
        data_dir = Path(__file__).parent.parent / 'data'
        descriptors_file = data_dir / 'data_item_descriptores.csv'
        quantiles_file = data_dir / 'data_item_quantiles.csv'
        
        # Cargar descriptores
        with open(descriptors_file, 'r', encoding='ISO-8859-1') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cursor.execute("""
                    INSERT OR REPLACE INTO items 
                    (Folio, Año, Fase, Materia, Evaluacion, Item_ID, Clave, 
                    Dificultad, "Discrim-SRpbis", a, b, Flags, 
                    Prueba, Pilotaje_Version, Pilotaje_Orden, 
                    Especificacion, n, Ancla, Categoria, Comentarios)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    row['Folio'], row['Año'], row['Fase'], row['Materia'], 
                    row['Evaluacion'], row['Item_ID'], row['Clave'],
                    row['Dificultad'], row['Discrim-SRpbis'], row['a'], row['b'], 
                    row['Flags'], row['Prueba'], row['Pilotaje_Version'],
                    row['Pilotaje_Orden'], row['Especificacion'], row['n'],
                    row['Ancla'], row.get('Categoria', ''), row.get('Comentarios', '')
                ))
        
        # Cargar quantiles
        with open(quantiles_file, 'r', encoding='ISO-8859-1') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cursor.execute("""
                    INSERT OR REPLACE INTO quantiles 
                    (Folio, Opcion, Superior, "Medio-Superior", "Medio-Inferior", "Grupo-Inferior")
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    row['Folio'], row['Opcion'], 
                    int(row['Superior']), 
                    int(row['Medio-Superior']), 
                    int(row['Medio-Inferior']), 
                    int(row['Grupo-Inferior'])
                ))
        logging.info(f"Datos de cuantiles cargados: {cursor.rowcount} filas")
        
        conn.commit()
        logging.info("Datos cargados exitosamente.")
    except Exception as e:
        logging.error(f"Error al cargar datos: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
    logging.info("Finalizando carga de datos desde CSV.")

__all__ = ['get_db_connection', 'init_db', 'load_data', 'load_data_from_csv', 'check_database']