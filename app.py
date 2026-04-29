from flask import Flask, request, jsonify, render_template_string
import json
import os
import math

app = Flask(__name__)
app.static_folder = os.path.join(os.path.dirname(__file__), 'static')

DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'products.json')

def load_products():
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def find_product_by_code(products, code):
    code = code.upper().strip()
    for p in products:
        if p['codigo'] == code:
            return p
    return None

def calculate_price(product, num_tableros):
    """
    Calcula precio total para un número entero de tableros (redondeo hacia arriba).
    """
    precio_tarifa = product.get('precio_tarifa', 0)
    descuento = product.get('descuento', 0)
    dim1 = product.get('dim1', 0)
    dim2 = product.get('dim2', 0)
    espesor = product.get('espesor', 0)
    
    # Área de un tablero en m²
    area_tablero = (dim1 * dim2) / 1000000.0
    
    # Siempre tableros enteros (ceiling)
    num_tableros = math.ceil(num_tableros)
    total_m2 = num_tableros * area_tablero
    
    # Precio con descuento
    precio_con_dto = precio_tarifa * (1 - descuento)
    coste_total = total_m2 * precio_con_dto
    
    return {
        'num_tableros': num_tableros,
        'total_m2': round(total_m2, 2),
        'precio_m2_sin_dto': round(precio_tarifa, 2),
        'descuento_aplicado': f"{descuento*100:.0f}%",
        'precio_m2_con_dto': round(precio_con_dto, 2),
        'coste_total': round(coste_total, 2),
        'area_tablero': round(area_tablero, 3)
    }

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/presupuesto', methods=['POST'])
def presupuesto():
    data = request.get_json()
    
    m2_input = data.get('m2', '').strip()
    tableros_input = data.get('tableros', '').strip()
    codigo = data.get('codigo', '').strip()
    
    if not codigo:
        return jsonify({'error': 'Introduce un código de producto'}), 400
    
    products = load_products()
    product = find_product_by_code(products, codigo)
    
    if not product:
        return jsonify({
            'error': f'Producto "{codigo}" no encontrado',
            'sugerencia': 'Usa el autocompletado o introduce el código exacto'
        }), 404
    
    # Calcular número de tableros
    dim1 = product.get('dim1', 0)
    dim2 = product.get('dim2', 0)
    area_tablero = (dim1 * dim2) / 1000000.0
    
    if tableros_input:
        try:
            num_tableros = float(tableros_input)
        except ValueError:
            return jsonify({'error': 'Número de tableros no válido'}), 400
    elif m2_input:
        try:
            m2 = float(m2_input)
            num_tableros = m2 / area_tablero if area_tablero > 0 else 0
        except ValueError:
            return jsonify({'error': 'Metros cuadrados no válidos'}), 400
    else:
        return jsonify({'error': 'Introduce metros cuadrados o número de tableros'}), 400
    
    result = calculate_price(product, num_tableros)
    
    return jsonify({
        'producto': product,
        'solicitud': {
            'm2': m2_input,
            'tableros': tableros_input,
            'codigo': codigo
        },
        'resultado': result
    })

@app.route('/api/productos', methods=['GET'])
def listar_productos():
    """Lista todos los productos para autocompletado"""
    products = load_products()
    return jsonify([{'codigo': p['codigo'], 'descripcion': p['descripcion']} for p in products])

@app.route('/api/buscar', methods=['GET'])
def buscar():
    q = request.args.get('q', '').upper()
    products = load_products()
    results = [p for p in products if q in p['codigo'] or q in p['descripcion'].upper()]
    return jsonify(results[:20])

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Presupuestador Melaminas</title>
    <style>
        :root {
            --primary: #00695C;
            --primary-dark: #004D40;
            --primary-light: #E0F2F1;
            --primary-hover: #004D40;
        }
        body { font-family: system-ui, -apple-system, sans-serif; max-width: 600px; margin: 40px auto; padding: 0 20px; background: #f5f5f5; }
        .header { display: flex; align-items: center; gap: 15px; margin-bottom: 8px; }
        .header img { width: 48px; height: 48px; border-radius: 50%; object-fit: contain; }
        h1 { color: var(--primary-dark); margin: 0; font-size: 26px; }
        .subtitle { color: #666; margin-bottom: 30px; font-size: 14px; }
        .form-card { background: white; padding: 30px; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        .field { margin-bottom: 20px; position: relative; }
        label { display: block; font-weight: 600; font-size: 14px; color: #333; margin-bottom: 6px; }
        input[type="text"], input[type="number"] { 
            width: 100%; padding: 12px 14px; font-size: 16px; 
            border: 2px solid #e0e0e0; border-radius: 8px; 
            box-sizing: border-box; transition: border-color 0.2s;
        }
        input:focus { outline: none; border-color: var(--primary); }
        input::placeholder { color: #aaa; }
        .row { display: flex; gap: 15px; }
        .row .field { flex: 1; }
        button { 
            width: 100%; padding: 14px; font-size: 16px; font-weight: 600;
            background: var(--primary); color: white; border: none; 
            border-radius: 8px; cursor: pointer; transition: background 0.2s;
        }
        button:hover { background: var(--primary-hover); }
        button:disabled { background: #ccc; cursor: not-allowed; }
        .result { 
            margin-top: 25px; padding: 25px; background: white; 
            border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            display: none;
        }
        .result.active { display: block; }
        .result h3 { margin: 0 0 5px 0; color: var(--primary-dark); font-size: 20px; }
        .result .code { color: #666; font-size: 14px; margin-bottom: 20px; }
        table { width: 100%; border-collapse: collapse; }
        td { padding: 10px 0; border-bottom: 1px solid #eee; }
        td:first-child { color: #666; width: 45%; }
        td:last-child { color: #333; font-weight: 500; text-align: right; }
        .total { font-size: 24px; font-weight: 700; color: var(--primary); }
        .error { 
            margin-top: 20px; padding: 15px 20px; background: #fff3f3; 
            color: #dc3545; border-radius: 8px; display: none;
        }
        .error.active { display: block; }
        .autocomplete-list {
            position: absolute; top: 100%; left: 0; right: 0;
            background: white; border: 1px solid #e0e0e0; 
            border-radius: 0 0 8px 8px; max-height: 200px; 
            overflow-y: auto; z-index: 100; display: none;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        .autocomplete-item {
            padding: 10px 14px; cursor: pointer; font-size: 14px;
            border-bottom: 1px solid #f0f0f0;
        }
        .autocomplete-item:hover { background: var(--primary-light); }
        .autocomplete-item .code { font-weight: 600; color: var(--primary); }
        .autocomplete-item .desc { color: #666; font-size: 13px; }
        .note { 
            margin-top: 15px; padding: 12px 15px; background: var(--primary-light); 
            border-radius: 8px; font-size: 13px; color: var(--primary-dark); display: none;
        }
        .note.active { display: block; }
    </style>
</head>
<body>
    <div class="header">
        <img src="/static/logo.png" alt="Logo">
        <h1>Presupuestador Melaminas</h1>
    </div>
    <p class="subtitle">1686 productos de 27 familias</p>
    
    <div class="form-card">
        <div class="field">
            <label for="codigo">Código de producto</label>
            <input type="text" id="codigo" placeholder="Ej: SUPERL24410" autocomplete="off">
            <div class="autocomplete-list" id="autocomplete"></div>
        </div>
        
        <div class="row">
            <div class="field">
                <label for="m2">Metros cuadrados</label>
                <input type="number" id="m2" placeholder="0.00" step="0.01" min="0">
            </div>
            <div class="field">
                <label for="tableros">Número de tableros</label>
                <input type="number" id="tableros" placeholder="0" step="1" min="0">
            </div>
        </div>
        
        <button onclick="calcular()">Calcular presupuesto</button>
        
        <div class="note" id="note">
            <strong>Nota:</strong> El cálculo siempre se redondea a <strong>tableros enteros</strong>.
        </div>
    </div>
    
    <div class="error" id="error"></div>
    
    <div class="result" id="result">
        <h3 id="res-desc"></h3>
        <div class="code" id="res-code"></div>
        <table>
            <tr><td>Cantidad solicitada</td><td id="res-qty"></td></tr>
            <tr><td>Tableros</td><td id="res-tableros"></td></tr>
            <tr><td>Área por tablero</td><td id="res-area"></td></tr>
            <tr><td>Total m²</td><td id="res-m2"></td></tr>
            <tr><td>Precio m² (tarifa)</td><td id="res-tarifa"></td></tr>
            <tr><td>Descuento aplicado</td><td id="res-dto"></td></tr>
            <tr><td>Precio m² neto</td><td id="res-neto"></td></tr>
            <tr><td><strong>COSTE TOTAL</strong></td><td class="total" id="res-total"></td></tr>
        </table>
    </div>

    <script>
        let productos = [];
        let selectedProduct = null;
        
        // Cargar productos al inicio
        fetch('/api/productos')
            .then(r => r.json())
            .then(data => { productos = data; });
        
        const codigoInput = document.getElementById('codigo');
        const autocomplete = document.getElementById('autocomplete');
        
        codigoInput.addEventListener('input', function() {
            const val = this.value.toUpperCase();
            if (val.length < 2) { autocomplete.style.display = 'none'; return; }
            
            const matches = productos.filter(p => 
                p.codigo.includes(val) || p.descripcion.toUpperCase().includes(val)
            ).slice(0, 10);
            
            if (matches.length === 0) { autocomplete.style.display = 'none'; return; }
            
            autocomplete.innerHTML = matches.map(p => 
                `<div class="autocomplete-item" onclick="seleccionar('${p.codigo}', '${p.descripcion.replace(/'/g, "\\'")}')">
                    <span class="code">${p.codigo}</span> - <span class="desc">${p.descripcion}</span>
                </div>`
            ).join('');
            autocomplete.style.display = 'block';
        });
        
        document.addEventListener('click', function(e) {
            if (!e.target.closest('.field')) autocomplete.style.display = 'none';
        });
        
        function seleccionar(codigo, desc) {
            codigoInput.value = codigo;
            selectedProduct = {codigo, descripcion: desc};
            autocomplete.style.display = 'none';
        }
        
        // Si escribe tableros, limpiar m2 y viceversa
        const m2Input = document.getElementById('m2');
        const tablerosInput = document.getElementById('tableros');
        
        m2Input.addEventListener('input', function() {
            if (this.value) tablerosInput.value = '';
        });
        tablerosInput.addEventListener('input', function() {
            if (this.value) m2Input.value = '';
        });
        
        async function calcular() {
            const codigo = codigoInput.value.trim();
            const m2 = m2Input.value.trim();
            const tableros = tablerosInput.value.trim();
            
            document.getElementById('error').classList.remove('active');
            document.getElementById('result').classList.remove('active');
            document.getElementById('note').classList.remove('active');
            
            if (!codigo) {
                showError('Introduce un código de producto');
                return;
            }
            if (!m2 && !tableros) {
                showError('Introduce metros cuadrados o número de tableros');
                return;
            }
            
            const res = await fetch('/api/presupuesto', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({m2, tableros, codigo})
            });
            
            const data = await res.json();
            
            if (data.error) {
                showError(data.error + (data.sugerencia ? '<br><small>' + data.sugerencia + '</small>' : ''));
                return;
            }
            
            document.getElementById('res-desc').textContent = data.producto.descripcion;
            document.getElementById('res-code').textContent = data.producto.codigo;
            document.getElementById('res-qty').textContent = 
                data.solicitud.m2 ? data.solicitud.m2 + ' m²' : data.solicitud.tableros + ' tableros';
            document.getElementById('res-tableros').textContent = data.resultado.num_tableros;
            document.getElementById('res-area').textContent = data.resultado.area_tablero + ' m²';
            document.getElementById('res-m2').textContent = data.resultado.total_m2 + ' m²';
            document.getElementById('res-tarifa').textContent = data.resultado.precio_m2_sin_dto + ' €/m²';
            document.getElementById('res-dto').textContent = data.resultado.descuento_aplicado;
            document.getElementById('res-neto').textContent = data.resultado.precio_m2_con_dto + ' €/m²';
            document.getElementById('res-total').textContent = data.resultado.coste_total + ' €';
            
            document.getElementById('result').classList.add('active');
            document.getElementById('note').classList.add('active');
        }
        
        function showError(msg) {
            document.getElementById('error').innerHTML = msg;
            document.getElementById('error').classList.add('active');
        }
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    import sys
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
