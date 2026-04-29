# Presupuestador Melaminas

Aplicación web para calcular presupuestos de productos de melamina y materiales de carpintería.

## Características

- **1686 productos** de **27 familias** (melaminas, aglomerados, MDF, rechapados, cantos, colas, parquet, etc.)
- Búsqueda por código con **autocompletado**
- Cálculo por **metros cuadrados** o por **número de tableros**
- Redondeo automático a **tableros enteros**
- Descuentos automáticos según familia de producto
- Diseño responsive con identidad corporativa

## Stack

- **Backend:** Flask + Gunicorn
- **Frontend:** Vanilla JS (HTML5 + CSS3)
- **Datos:** JSON estático (sincronizable con Google Sheets)

## Despliegue en Render (Recomendado)

1. Ve a [render.com](https://render.com) y crea una cuenta
2. Crea un nuevo **Web Service**
3. Selecciona **Deploy an existing repository from specific branch** o sube el código manualmente
4. Configura:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Añade variable de entorno:
   - `SHEET_URL` (opcional): URL de exportación del Excel de Google Sheets
6. Click en **Create Web Service**

## Sincronización automática

Para mantener los precios actualizados desde el Excel:

```bash
# Manual
python3 sync.py

# Automático (cron cada 12 horas)
0 */12 * * * cd /ruta/a/la/app && python3 sync.py
```

En Render, puedes crear un **Cron Job** separado que ejecute `python3 sync.py`.

## Variables de entorno

- `PORT`: Puerto de la app (default: 5000)
- `SHEET_URL`: URL de exportación XLSX de Google Sheets (opcional)

## Estructura

```
presupuestos/
├── app.py              # Aplicación Flask
├── data/
│   └── products.json   # Base de datos de productos
├── static/
│   └── logo.png        # Logo corporativo
├── sync.py             # Script de sincronización
├── requirements.txt    # Dependencias Python
├── Dockerfile          # Para despliegue containerizado
├── render.yaml         # Configuración de Render
└── README.md           # Este archivo
```

## Desarrollo local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar en modo desarrollo
python3 app.py

# Ejecutar con Gunicorn (producción)
gunicorn app:app
```

La app estará disponible en `http://localhost:5000`
