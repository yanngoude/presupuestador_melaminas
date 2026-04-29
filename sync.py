import openpyxl
import json
import os
import sys

# URL de descarga del Excel desde Google Drive/Sheets
# El usuario debe actualizar esto con su URL de exportación
SHEET_URL = os.environ.get('SHEET_URL', 'https://docs.google.com/spreadsheets/d/10zDD_v-S5dVAEDmK1s7BeKQ1qcRhjV7X/export?format=xlsx')
DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'products.json')
TMP_PATH = '/tmp/melaminas_sync.xlsx'

SKIP_SHEETS = {'Hoja4', 'Hoja5', 'Hoja6', 'Hoja7', 'Hoja8', 'Hoja9', 'Hoja10', 'TEXTILES'}

def download_sheet():
    """Descarga el Excel desde Google Sheets"""
    print(f"[DOWNLOAD] {SHEET_URL}")
    import urllib.request
    try:
        urllib.request.urlretrieve(SHEET_URL, TMP_PATH)
        print(f"[OK] Descargado a {TMP_PATH}")
        return True
    except Exception as e:
        print(f"[ERROR] No se pudo descargar: {e}")
        return False

def extract_all_sheets(filepath):
    """Extrae productos de todas las hojas"""
    wb = openpyxl.load_workbook(filepath, data_only=True)
    all_products = []
    
    for sheet_name in wb.sheetnames:
        if sheet_name in SKIP_SHEETS:
            print(f"[SKIP] {sheet_name}")
            continue
        
        ws = wb[sheet_name]
        products = []
        empty_streak = 0
        
        for r in range(1, 401):
            if empty_streak > 5:
                break
                
            codigo = ws.cell(r, 4).value
            descripcion = ws.cell(r, 5).value
            
            if not codigo or not descripcion:
                empty_streak += 1
                continue
            
            empty_streak = 0
            codigo = str(codigo).strip()
            descripcion = str(descripcion).strip()
            
            if not (any(c.isupper() for c in codigo) and any(c.isdigit() for c in codigo)):
                continue
            
            try:
                precio_tarifa = float(ws.cell(r, 10).value or 0)
                coste_neto = float(ws.cell(r, 12).value or 0)
                
                if precio_tarifa <= 0 and coste_neto <= 0:
                    continue
                
                products.append({
                    'hoja': sheet_name,
                    'familia': str(ws.cell(r, 2).value or ''),
                    'codigo_interno': str(ws.cell(r, 3).value or ''),
                    'codigo': codigo,
                    'descripcion': descripcion,
                    'espesor': float(ws.cell(r, 6).value or 0),
                    'dim1': float(ws.cell(r, 7).value or 0),
                    'dim2': float(ws.cell(r, 8).value or 0),
                    'precio_pvp': float(ws.cell(r, 9).value or 0),
                    'precio_tarifa': precio_tarifa,
                    'descuento': float(ws.cell(r, 11).value or 0),
                    'coste_neto': coste_neto
                })
            except:
                continue
        
        all_products.extend(products)
        print(f"[EXTRACT] {sheet_name}: {len(products)} productos")
    
    return all_products

def save_products(products):
    """Guarda los productos en JSON"""
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    with open(DATA_PATH, 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    print(f"[SAVE] {len(products)} productos guardados en {DATA_PATH}")

def main():
    print("=== SYNC START ===")
    
    # Descargar
    if not download_sheet():
        print("[ABORT] No se pudo descargar el Excel")
        sys.exit(1)
    
    # Extraer
    products = extract_all_sheets(TMP_PATH)
    
    # Guardar
    save_products(products)
    
    print(f"=== SYNC COMPLETE: {len(products)} productos ===")

if __name__ == '__main__':
    main()
