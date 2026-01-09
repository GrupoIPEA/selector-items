# Selector de Items - Sistema de Análisis Estadístico de Pruebas Estandarizadas

## Descripción del Proyecto

Este proyecto fue desarrollado en **2021** por el **Grupo IPEA Mexico** para la **Secretaría de Educación del Gobierno del Estado de Yucatán**. 

El sistema tiene como propósito realizar un **análisis estadístico y comparativo** de diferentes ítems de pruebas estandarizadas, permitiendo a los analistas evaluar y clasificar los ítems según su idoneidad psicométrica.

## Propósito

El sistema permite:
- Analizar y comparar ítems de pruebas estandarizadas mediante métodos estadísticos avanzados
- Visualizar descriptores psicométricos de cada ítem
- Comparar distribuciones de cuantiles entre grupos de sustentantes
- Clasificar ítems en categorías de idoneidad (Aceptado, Rechazado, Reservado)
- Exportar resultados para análisis posterior

## Características Principales

### 1. Selección de Ítems
- Búsqueda por **Especificación** (código de especificación del ítem)
- Búsqueda por **Folio** (identificador único del ítem)
- Selección múltiple para análisis comparativo

### 2. Tabla de Descriptores
Visualización detallada de los descriptores psicométricos de cada ítem:
- **Folio**: Identificador único del ítem
- **Año**: Año de aplicación
- **Fase**: Fase de la prueba
- **Materia**: Materia evaluada (Español, Matemáticas, etc.)
- **Prueba**: Tipo de prueba (ej: IDAEPY)
- **Versión**: Versión del pilotaje
- **Orden**: Orden del ítem en la prueba
- **n**: Tamaño muestral
- **Ancla**: Indicador de ítem ancla
- **Dificultad**: Parámetro de dificultad (θ)
- **Discriminación**: Índice de discriminación (SRpbis)
- **a**: Parámetro de discriminación (modelo IRT)
- **b**: Parámetro de dificultad (modelo IRT)
- **Clave**: Respuesta correcta del ítem

![Tabla de Descriptores](images/selector_descriptores.png)

### 3. Gráficos Comparativos de Cuantiles
- Visualización de distribuciones de cuantiles para cada opción de respuesta
- Comparación entre diferentes grupos de sustentantes (Grupo Inferior, Medio-Inferior, Medio-Superior, Superior)
- Análisis comparativo de múltiples ítems simultáneamente

![Gráficos Comparativos de Cuantiles](images/vizualizacion_cuantiles.png)

### 4. Clasificación de Ítems
- **Aceptado**: Ítems que cumplen con los criterios de idoneidad psicométrica
- **Rechazado**: Ítems que no cumplen con los criterios establecidos
- **Reservado**: Ítems que requieren revisión adicional
- **Comentarios**: Campo de texto para anotaciones adicionales sobre cada ítem

![Clasificación de Ítems](images/clasificacion_item.png)

### 5. Gráfico de Comparación de Parámetros IRT
- Visualización bidimensional de parámetros **a** (discriminación) y **b** (dificultad)
- Regiones de idoneidad:
  - 🟢 **Verde**: Región óptima (alta discriminación, dificultad adecuada)
  - 🟡 **Amarillo**: Región aceptable (parámetros dentro de rango adecuado)
  - 🔴 **Rojo**: Región de alerta (parámetros fuera del rango recomendado)

![Gráfico de Parámetros IRT - Dificultad vs Discriminación](images/dificultad_discriminacion.png)

### 6. Exportación de Resultados
- Descarga de ítems clasificados por categoría (Aceptado, Rechazado, Reservado)
- Exportación en formato Excel (.xlsx)
- Generación de listados en formato texto plano para fácil manipulación

![Exportación de Resultados](images/exportar_resultados.png)

## Estructura de Datos de Entrada

El sistema requiere dos archivos CSV en formato `ISO-8859-1` ubicados en el directorio `data/`:

### 1. Archivo de Descriptores (`data_item_descriptores.csv`)

Este archivo contiene los descriptores psicométricos de cada ítem.

**Columnas requeridas:**

| Columna | Tipo | Descripción |
|---------|------|-------------|
| `Folio` | TEXT | Identificador único del ítem (PRIMARY KEY) |
| `Seleccion` | TEXT | Campo opcional para selección |
| `Año` | INTEGER | Año de aplicación de la prueba |
| `Fase` | TEXT | Fase de la prueba (ej: "3") |
| `Materia` | TEXT | Materia evaluada (ej: "Español", "Matemáticas") |
| `Evaluacion` | TEXT | Tipo de evaluación |
| `Item_ID` | TEXT | Identificador alternativo del ítem |
| `Clave` | TEXT | Respuesta correcta (A, B, C, D, etc.) |
| `Dificultad` | REAL | Parámetro de dificultad (0-1) |
| `Discrim-SRpbis` | REAL | Índice de discriminación |
| `a` | REAL | Parámetro de discriminación IRT |
| `b` | REAL | Parámetro de dificultad IRT |
| `Flags` | TEXT | Marcadores adicionales |
| `Prueba` | TEXT | Nombre de la prueba (ej: "IDAEPY") |
| `Pilotaje_Version` | INTEGER | Versión del pilotaje (1, 2, 3, "Ancla") |
| `Pilotaje_Orden` | INTEGER | Orden del ítem en el pilotaje |
| `Especificacion` | TEXT | Código de especificación del ítem |
| `n` | INTEGER | Tamaño muestral |
| `Ancla` | TEXT | Indicador de ítem ancla |
| `Categoria` | TEXT | Clasificación del ítem (opcional) |
| `Comentarios` | TEXT | Comentarios sobre el ítem (opcional) |

**Ejemplo de datos:**
```csv
Folio,Año,Fase,Materia,Evaluacion,Item_ID,Clave,Dificultad,Discrim-SRpbis,a,b,Flags,Prueba,Pilotaje_Version,Pilotaje_Orden,Especificacion,n,Ancla
9430,2023,3,Español,,E3V1_R1_9430_B,B,0.6569,0.2055,0.5131,-0.192,,IDAEPY,1,1,2693,274,
10041,2024,3,Matemáticas,,M4V1_R07_10041_A,A,0.7429,0.4308,1.1651,-0.5588,,IDAEPY,1,7,2822,490,
```

### 2. Archivo de Cuantiles (`data_item_quantiles.csv`)

Este archivo contiene la distribución de cuantiles para cada opción de respuesta de cada ítem.

**Columnas requeridas:**

| Columna | Tipo | Descripción |
|---------|------|-------------|
| `Folio` | TEXT | Identificador del ítem (FK a items.Folio) |
| `Opcion` | TEXT | Opción de respuesta (A, B, C, D, etc.) |
| `Grupo-Inferior` | INTEGER | Porcentaje o frecuencia en grupo inferior |
| `Medio-Inferior` | INTEGER | Porcentaje o frecuencia en grupo medio-inferior |
| `Medio-Superior` | INTEGER | Porcentaje o frecuencia en grupo medio-superior |
| `Superior` | INTEGER | Porcentaje o frecuencia en grupo superior |

**Ejemplo de datos:**
```csv
Folio,Opcion,Grupo-Inferior,Medio-Inferior,Medio-Superior,Superior
10069,A,22,11,5,0
10069,B,16,14,4,1
10069,C,61,108,114,126
10031,A,45,93,97,114
10031,B,29,19,8,4
```

**Nota importante:** Un mismo ítem (Folio) puede tener múltiples filas, una por cada opción de respuesta (A, B, C, D, etc.).

## Instalación y Configuración

### Requisitos Previos

- Docker y Docker Compose instalados (recomendado)
- O Python 3.12+ con pip/uv instalado

### Instalación con Docker (Recomendado)

1. **Clonar o descargar el repositorio**

2. **Ubicar los archivos de datos**
   - Colocar `data_item_descriptores.csv` en `data/`
   - Colocar `data_item_quantiles.csv` en `data/`

3. **Construir y ejecutar el contenedor**
   ```bash
   cd item_manager
   docker-compose up --build
   ```

4. **Acceder a la aplicación**
   - Abrir navegador en: `http://localhost:5000`

### Instalación Manual (Sin Docker)

1. **Crear entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

2. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```
   O usando `uv` (más rápido):
   ```bash
   pip install uv
   uv pip install -r requirements.txt
   ```

3. **Ejecutar la aplicación**
   ```bash
   python app.py
   ```

4. **Acceder a la aplicación**
   - Abrir navegador en: `http://localhost:5000`

## Uso del Sistema

### Búsqueda de Ítems

1. **Por Especificación:**
   - Ingresar el código de especificación en el campo de búsqueda
   - El sistema mostrará todos los ítems que coincidan

2. **Por Folio:**
   - Ingresar el folio del ítem específico
   - El sistema mostrará únicamente ese ítem

### Análisis Comparativo

1. Seleccionar los ítems a comparar desde la lista de resultados
2. El sistema generará automáticamente:
   - Tabla comparativa de descriptores
   - Gráficos de cuantiles para cada opción
   - Gráfico de dispersión de parámetros IRT

### Clasificación de Ítems

1. Seleccionar un ítem de la lista
2. Elegir la categoría (Aceptado, Rechazado, Reservado)
3. Agregar comentarios si es necesario
4. Los cambios se guardan automáticamente en la base de datos

### Exportación de Resultados

1. Seleccionar la categoría a exportar
2. Hacer clic en "Descargar"
3. Se generará un archivo Excel con todos los ítems de esa categoría
4. El archivo incluye: Folio, Año, Materia, Especificación y Categoría

## Estructura del Proyecto

```
item_manager/
├── app.py                 # Aplicación principal Flask
├── config.py              # Configuración del sistema
├── requirements.txt       # Dependencias Python
├── README.md              # Documentación del proyecto
├── Dockerfile            # Configuración Docker
├── docker-compose.yml    # Orquestación Docker
├── .dockerignore         # Archivos excluidos de Docker
├── items.db              # Base de datos SQLite (se genera automáticamente)
├── data/                 # Directorio de datos CSV
│   ├── data_item_descriptores.csv
│   └── data_item_quantiles.csv
├── images/               # Capturas de pantalla del sistema
│   ├── selector_descriptores.png
│   ├── vizualizacion_cuantiles.png
│   ├── clasificacion_item.png
│   ├── dificultad_discriminacion.png
│   └── exportar_resultados.png
├── static/               # Archivos estáticos
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── main.js
├── templates/            # Plantillas HTML
│   └── index.html
└── utils/                # Utilidades del sistema
    ├── __init__.py
    ├── database.py       # Funciones de base de datos
    └── helpers.py        # Funciones auxiliares
```

## Tecnologías Utilizadas

- **Backend:**
  - Python 3.12
  - Flask 3.0+
  - SQLite
  - Pandas 2.2+
  - OpenPyXL / XlsxWriter

- **Frontend:**
  - HTML5
  - CSS3
  - JavaScript (Vanilla)
  - Plotly.js (para gráficos interactivos)

- **DevOps:**
  - Docker
  - Docker Compose
  - uv (instalador de paquetes Python)

## Notas Importantes

- La base de datos SQLite (`items.db`) se genera automáticamente al iniciar la aplicación
- Los datos CSV se cargan automáticamente si la base de datos está vacía
- Los cambios en clasificaciones y comentarios se guardan en tiempo real
- La aplicación está configurada para modo desarrollo (debug=True)

## Solución de Problemas

### Error: Puerto 5000 ya está en uso

Modificar `docker-compose.yml` o `app.py` para usar otro puerto:
```yaml
ports:
  - "5001:5000"  # Cambiar 5001 por el puerto deseado
```

### Error: No se encuentran los archivos CSV

Verificar que los archivos estén en `data/` con los nombres correctos:
- `data_item_descriptores.csv`
- `data_item_quantiles.csv`

### Error: Codificación de caracteres

Los archivos CSV deben estar en codificación `ISO-8859-1` (Latin-1) para soportar caracteres especiales en español.

## Licencia

Desarrollado para la Secretaría de Educación del Gobierno del Estado de Yucatán por el Grupo IPEA Mexico (2021).

## Créditos

- **Desarrollado por:** Grupo IPEA Mexico
- **Cliente:** Secretaría de Educación del Gobierno del Estado de Yucatán
- **Año:** 2021

---

## Visualización de la Aplicación completa

![Aplicación completa](images/aplicacion_full.png)