# Usar Python 3.12 para mejor compatibilidad con pandas
FROM python:3.12-slim

# Instalar dependencias del sistema necesarias para compilar paquetes si es necesario
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar uv usando pip (más rápido para Docker builds)
RUN pip install --no-cache-dir uv

# Establecer el directorio de trabajo
WORKDIR /app

# Copiar el archivo de requisitos
COPY requirements.txt .

# Instalar las dependencias usando uv (mucho más rápido que pip)
RUN uv pip install --system -r requirements.txt

# Copiar el resto de los archivos de la aplicación
COPY . .

# Exponer el puerto que usa Flask
EXPOSE 5000

# Comando para ejecutar la aplicación
CMD ["python", "app.py"]

