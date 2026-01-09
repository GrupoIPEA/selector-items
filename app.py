# Importaciones
from flask import Flask, render_template, request, jsonify, send_file
from utils import get_db_connection, init_db, load_data, load_data_from_csv
from utils.helpers import get_items, save_comment, get_quantiles, update_category, download_category, check_database
import os
import json
import logging
import csv
from pathlib import Path
import sqlite3
import pandas as pd
from io import BytesIO
from datetime import datetime
from contextlib import closing
import traceback  # Añade esta importación al principio del archivo

# Configuración inicial
app = Flask(__name__)
logging.basicConfig(level=logging.DEBUG)

# Funciones auxiliares
def get_db():
    db_path = Path(__file__).parent / 'items.db'
    logging.info(f"Conectando a la base de datos: {db_path}")
    return closing(sqlite3.connect(str(db_path)))

def save_comment(folio, comment):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute("UPDATE items SET Comentarios = ? WHERE Folio = ?", (comment, folio))
        db.commit()  # Ensure the comment is saved
    return {"status": "success", "message": "Comment saved"}

def update_category(folio, category):
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute("UPDATE items SET Categoria = ? WHERE Folio = ?", (category, folio))
        db.commit()  # Ensure the category is updated
    return {"status": "success", "message": "Category updated"}

def verify_table_structure():
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute("PRAGMA table_info(items)")
        columns = cursor.fetchall()
        logging.info(f"Estructura de la tabla 'items': {columns}")
        
        cursor.execute("PRAGMA table_info(quantiles)")
        columns = cursor.fetchall()
        logging.info(f"Estructura de la tabla 'quantiles': {columns}")

def get_items(especificacion=None, folio=None):
    with get_db() as conn:
        cursor = conn.cursor()
        if especificacion:
            cursor.execute("SELECT * FROM items WHERE Especificacion = ?", (especificacion,))
        elif folio:
            cursor.execute("SELECT * FROM items WHERE Folio = ?", (folio,))
        else:
            return []
        columns = [column[0] for column in cursor.description]
        items = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return items

def get_quantiles(folios):
    logging.info(f"Buscando quantiles para los folios: {folios}")
    with get_db() as conn:
        cursor = conn.cursor()
        result = {}
        for folio in folios:
            cursor.execute("SELECT * FROM quantiles WHERE Folio = ?", (folio,))
            quantiles = cursor.fetchall()
            if not quantiles:
                logging.warning(f"No se encontraron datos de cuantiles para el folio {folio}")
                continue
            
            result[folio] = {}
            for row in quantiles:
                opcion = row[1]  # Asumiendo que la columna 'Opcion' es la segunda en la tabla
                result[folio][opcion] = dict(zip([column[0] for column in cursor.description], row))
    logging.info(f"Resultados de quantiles: {result}")
    return result

def load_data_from_csv():
    logging.info("Iniciando carga de datos desde CSV...")
    try:
        with get_db() as db:
            cursor = db.cursor()
            
            # Ruta al archivo CSV
            data_dir = Path(__file__).parent / 'data'
            descriptors_file = data_dir / 'data_item_descriptores.csv'
            quantiles_file = data_dir / 'data_item_quantiles.csv'
            
            logging.info(f"Verificando existencia de archivos CSV...")
            if not descriptors_file.exists():
                logging.error(f"El archivo {descriptors_file} no existe.")
                return
            if not quantiles_file.exists():
                logging.error(f"El archivo {quantiles_file} no existe.")
                return
            
            logging.info(f"Cargando datos de {descriptors_file}")
            # Cargar descriptores
            with open(descriptors_file, 'r', encoding='ISO-8859-1') as f:
                reader = csv.DictReader(f)
                columns = reader.fieldnames
                logging.info(f"Columnas en el archivo CSV de descriptores: {columns}")
                for i, row in enumerate(reader):
                    try:
                        cursor.execute("""
                            INSERT OR REPLACE INTO items 
                            (Folio, Año, Fase, Materia, Evaluacion, Item_ID, Clave, Dificultad, "Discrim-SRpbis", a, b, Flags, Prueba, Pilotaje_Version, Pilotaje_Orden, Especificacion, n, Ancla, Categoria, Comentarios)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            row.get('Folio'), row.get('Año'), row.get('Fase'), row.get('Materia'),
                            row.get('Evaluacion'), row.get('Item_ID'), row.get('Clave'),
                            row.get('Dificultad'), row.get('Discrim-SRpbis'), row.get('a'), row.get('b'),
                            row.get('Flags'), row.get('Prueba'), row.get('Pilotaje_Version'),
                            row.get('Pilotaje_Orden'), row.get('Especificacion'), row.get('n'),
                            row.get('Ancla'), row.get('Categoria'), row.get('Comentarios')
                        ))
                        if i % 100 == 0:
                            logging.info(f"Procesadas {i} filas de descriptores")
                        if i < 5:
                            logging.info(f"Muestra de fila de descriptores: {row}")
                    except Exception as e:
                        logging.error(f"Error al procesar fila {i} de descriptores: {str(e)}")
                        logging.error(f"Contenido de la fila: {row}")
            
            logging.info(f"Cargando datos de {quantiles_file}")
            # Cargar quantiles
            with open(quantiles_file, 'r', encoding='ISO-8859-1') as f:
                reader = csv.DictReader(f)
                for i, row in enumerate(reader):
                    try:
                        cursor.execute("""
                            INSERT OR REPLACE INTO quantiles 
                            (Folio, Opcion, Superior, "Medio-Superior", "Medio-Inferior", "Grupo-Inferior")
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (row['Folio'], row['Opcion'], row['Superior'], row['Medio-Superior'], row['Medio-Inferior'], row['Grupo-Inferior']))
                        if i % 100 == 0:
                            logging.info(f"Procesadas {i} filas de quantiles")
                    except Exception as e:
                        logging.error(f"Error al procesar fila {i} de quantiles: {str(e)}")
                        logging.error(f"Contenido de la fila: {row}")
            
            db.commit()
            
            # Verificar la carga de datos
            cursor.execute("SELECT COUNT(*) FROM items")
            items_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM quantiles")
            quantiles_count = cursor.fetchone()[0]
            logging.info(f"Total de items cargados: {items_count}")
            logging.info(f"Total de quantiles cargados: {quantiles_count}")
            
            # Muestra de datos cargados
            cursor.execute("SELECT * FROM items LIMIT 5")
            sample_items = cursor.fetchall()
            logging.info(f"Muestra de items cargados: {sample_items}")
            
        logging.info("Datos cargados exitosamente.")
    except Exception as e:
        logging.error(f"Error al cargar datos: {str(e)}")
        logging.error(traceback.format_exc())
    logging.info("Finalizando carga de datos desde CSV.")

def verify_database_content():
    with get_db() as db:
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM items")
        count = cursor.fetchone()[0]
        logging.info(f"Número total de ítems en la base de datos: {count}")
        
        cursor.execute("SELECT DISTINCT Especificacion FROM items LIMIT 5")
        specs = cursor.fetchall()
        logging.info(f"Primeras 5 especificaciones en la base de datos: {specs}")

def update_items_table():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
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
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS quantiles (
            Folio TEXT,
            Opcion TEXT,
            Superior REAL,
            "Medio-Superior" REAL,
            "Medio-Inferior" REAL,
            "Grupo-Inferior" REAL,
            PRIMARY KEY (Folio, Opcion)
        )
        ''')
        conn.commit()

# Rutas de Flask
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_items', methods=['POST'])
def api_get_items():
    data = request.json
    if 'especificacion' in data:
        items = get_items(especificacion=data['especificacion'])
    elif 'folio' in data:
        items = get_items(folio=data['folio'])
    else:
        return jsonify({"error": "Se requiere especificación o folio"}), 400
    return jsonify(items)

@app.route('/get_quantiles', methods=['POST'])
def api_get_quantiles():
    folios = request.json['folios']
    quantiles = get_quantiles(folios)
    return jsonify(quantiles)

@app.route('/check_database', methods=['GET'])
def check_database():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM items")
        items_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM quantiles")
        quantiles_count = cursor.fetchone()[0]
        cursor.execute("SELECT * FROM items LIMIT 5")
        sample_items = cursor.fetchall()
        cursor.execute("SELECT * FROM quantiles LIMIT 5")
        sample_quantiles = cursor.fetchall()
    
    return jsonify({
        "items_count": items_count,
        "quantiles_count": quantiles_count,
        "sample_items": sample_items,
        "sample_quantiles": sample_quantiles
    })

@app.route('/check_csv', methods=['GET'])
def check_csv():
    data_dir = Path(__file__).parent / 'data'
    descriptors_file = data_dir / 'data_item_descriptores.csv'
    
    descriptors_sample = []
    
    with open(descriptors_file, 'r', encoding='ISO-8859-1') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i < 5:
                descriptors_sample.append(row)
            else:
                break
    
    return jsonify({
        "descriptors_sample": descriptors_sample,
        "columns": list(descriptors_sample[0].keys() if descriptors_sample else [])
    })

@app.route('/save_comment', methods=['POST'])
def api_save_comment():
    data = request.json
    folio = data['folio']
    comment = data['comment']
    
    # Aquí, guarde el comentario en su base de datos
    # Por ejemplo:
    # db.save_item_comment(folio, comment)
    
    return jsonify({'success': True})

@app.route('/update_category', methods=['POST'])
def api_update_category():
    data = request.json
    result = update_category(data['folio'], data['category'])
    return jsonify(result)

@app.route('/download_category', methods=['POST'])
def api_download_category():
    category = request.json['category']
    file_path = download_category(category)
    return send_file(file_path, as_attachment=True)

@app.route('/get_quantile_data', methods=['GET'])
def get_quantile_data():
    folio1 = request.args.get('folio1')
    folio2 = request.args.get('folio2')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM quantiles WHERE Folio = ?", (folio1,))
    data1 = cursor.fetchall()
    
    cursor.execute("SELECT * FROM quantiles WHERE Folio = ?", (folio2,))
    data2 = cursor.fetchall()
    
    conn.close()
    
    return jsonify({'folio1': data1, 'folio2': data2})

@app.route('/download_items/<category>')
def download_items(category):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if category == 'all':
        cursor.execute("SELECT * FROM items")
    else:
        cursor.execute("SELECT * FROM items WHERE Materia = ?", (category,))
    
    items = cursor.fetchall()
    conn.close()
    
    # Crear un DataFrame con los resultados
    df = pd.DataFrame(items, columns=['Folio', 'Año', 'Materia', 'Especificacion', 'Categoria'])
    
    # Obtener la fecha y hora actual
    current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Crear un objeto BytesIO para guardar el archivo Excel
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, sheet_name='Items', index=False)
    
    output.seek(0)
    
    # Crear el nombre del archivo con la categoría y la fecha/hora
    filename = f'items_{category}_{current_time}.xlsx'
    
    return send_file(output, 
                     attachment_filename=filename,
                     as_attachment=True,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@app.route('/get_categorized_folios', methods=['GET'])
def get_categorized_folios():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT Folio, Categoria FROM items WHERE Categoria IS NOT NULL")
        items = cursor.fetchall()

    aceptados = []
    reservados = []
    rechazados = []

    for item in items:
        if isinstance(item, sqlite3.Row):
            # Si el resultado es un objeto Row, conviértelo a un diccionario
            item = dict(item)
        elif isinstance(item, tuple):
            # Si el resultado es una tupla, crea un diccionario con las claves 'Folio' y 'Categoria'
            item = {'Folio': item[0], 'Categoria': item[1]}

        if item['Categoria'] == 'Aceptado':
            aceptados.append(item['Folio'])
        elif item['Categoria'] == 'Reservado':
            reservados.append(item['Folio'])
        elif item['Categoria'] == 'Rechazado':
            rechazados.append(item['Folio'])

    return jsonify({
        'aceptados': aceptados,
        'reservados': reservados,
        'rechazados': rechazados
    })

# Función de inicialización
def init_app():
    # Update or create the items table and quantiles table if not exist
    update_items_table()
    verify_table_structure()
    
    # Load data from CSV only if the tables are empty
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM items")
        item_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM quantiles")
        quantile_count = cursor.fetchone()[0]
        
        if item_count == 0 and quantile_count == 0:
            logging.info("Database is empty, loading data from CSV.")
            load_data_from_csv()
        else:
            logging.info("Database already contains data, skipping CSV load.")
    
    verify_database_content()


# Bloque principal
if __name__ == '__main__':
    init_app()
    # Usar 0.0.0.0 para que sea accesible desde fuera del contenedor
    app.run(debug=True, host='0.0.0.0', port=5000)