# app.py - Mi Recetario Digital (Hito 2 - Datos en Memoria)

from flask import Flask, jsonify, request, render_template, abort, redirect, url_for

app = Flask(__name__)
app.config['SECRET_KEY'] = 'recetario-secreto-hito2'

# ============================================================
# DATOS EN MEMORIA (Listas de diccionarios)
# ============================================================

# Categorías predefinidas
categorias = [
    {'id': 1, 'nombre': 'Desayuno', 'icono': 'fa-sun', 'color': 'warning'},
    {'id': 2, 'nombre': 'Comida', 'icono': 'fa-utensils', 'color': 'success'},
    {'id': 3, 'nombre': 'Postre', 'icono': 'fa-cake-candles', 'color': 'danger'},
    {'id': 4, 'nombre': 'Bebida', 'icono': 'fa-mug-hot', 'color': 'info'}
]

# Recetas (datos de prueba - mínimo 3)
recetas = [
    {
        'id': 1,
        'titulo': 'Panqueques Esponjosos',
        'descripcion': 'Los mejores panqueques para empezar el día',
        'ingredientes': '1 taza de harina\n2 huevos\n1 taza de leche\n2 cdas de azúcar',
        'instrucciones': 'Mezclar ingredientes secos\nAgregar líquidos\nCocinar en sartén caliente',
        'tiempo_preparacion': 15,
        'dificultad': 'Fácil',
        'porciones': 4,
        'categoria_id': 1,
        'likes': 0,
        'vistas': 1
    },
    {
        'id': 2,
        'titulo': 'Pasta Alfredo',
        'descripcion': 'Pasta cremosa con salsa Alfredo casera',
        'ingredientes': '400g pasta\n200ml crema\n100g queso parmesano\n2 dientes ajo\nMantequilla',
        'instrucciones': 'Cocinar pasta\nPreparar salsa\nMezclar y servir',
        'tiempo_preparacion': 25,
        'dificultad': 'Media',
        'porciones': 4,
        'categoria_id': 2,
        'likes': 0,
        'vistas': 1
    },
    {
        'id': 3,
        'titulo': 'Brownie de Chocolate',
        'descripcion': 'Brownie súper chocolatoso y húmedo',
        'ingredientes': '200g chocolate\n150g mantequilla\n3 huevos\n200g azúcar\n100g harina',
        'instrucciones': 'Derretir chocolate\nMezclar huevos\nHornear 25 min',
        'tiempo_preparacion': 40,
        'dificultad': 'Media',
        'porciones': 8,
        'categoria_id': 3,
        'likes': 0,
        'vistas': 1
    }
]

# Contador para IDs automáticos
_next_id = 4

# ============================================================
# FUNCIÓN PARA OBTENER CATEGORÍA POR ID
# ============================================================

def get_categoria(id):
    for c in categorias:
        if c['id'] == id:
            return c
    return None

def get_categoria_nombre(id):
    cat = get_categoria(id)
    return cat['nombre'] if cat else None

def get_categoria_color(id):
    cat = get_categoria(id)
    return cat['color'] if cat else 'secondary'
# ============================================================
#  SE REGISTRAN FUNCIONES PARA USARLAS EN LOS TEMPLATES
# ============================================================

@app.context_processor
def utility_processor():
    return {
        'get_categoria_nombre': get_categoria_nombre,
        'get_categoria_color': get_categoria_color
    }

# ============================================================
# RUTAS HTML (Páginas web)
# ============================================================

@app.route('/')
def index():
    """Página de inicio - muestra últimas recetas y destacadas"""
    # Últimas 3 recetas
    ultimas = recetas[-3:] if len(recetas) >= 3 else recetas
    # Destacadas (más likes) - ordenadas por likes
    destacadas = sorted(recetas, key=lambda x: x['likes'], reverse=True)[:3]
    
    return render_template('index.html',
                          titulo='Inicio',
                          recetas=ultimas,
                          destacadas=destacadas,
                          categorias=categorias,
                          total_recetas=len(recetas))

@app.route('/recetas/')
def lista_recetas():
    """Lista de todas las recetas"""
    # Agregar nombre de categoría a cada receta
    for r in recetas:
        r['categoria_nombre'] = get_categoria_nombre(r['categoria_id'])
        r['categoria_color'] = get_categoria_color(r['categoria_id'])
    
    return render_template('recetas/lista.html',
                          titulo='Todas las Recetas',
                          recetas=recetas)

@app.route('/recetas/<int:id>')
def detalle_receta(id):
    """Detalle de una receta específica"""
    receta = None
    for r in recetas:
        if r['id'] == id:
            receta = r
            # Incrementar vistas
            r['vistas'] += 1
            break
    
    if receta is None:
        abort(404)
    
    receta['categoria_nombre'] = get_categoria_nombre(receta['categoria_id'])
    receta['categoria_color'] = get_categoria_color(receta['categoria_id'])
    
    # Procesar ingredientes e instrucciones como listas
    receta['ingredientes_lista'] = receta['ingredientes'].split('\n') if receta['ingredientes'] else []
    receta['instrucciones_lista'] = receta['instrucciones'].split('\n') if receta['instrucciones'] else []
    
    return render_template('recetas/detalle.html',
                          titulo=receta['titulo'],
                          receta=receta)

# ============================================================
# RUTAS API REST (GET)
# ============================================================

@app.route('/api/recetas/', methods=['GET'])
def api_recetas_listar():
    """API: Listar todas las recetas"""
    # Agregar nombre de categoría a cada receta
    for r in recetas:
        r['categoria_nombre'] = get_categoria_nombre(r['categoria_id'])
    
    return jsonify({
        'total': len(recetas),
        'recetas': recetas
    })

@app.route('/api/recetas/<int:id>', methods=['GET'])
def api_recetas_detalle(id):
    """API: Obtener receta por ID"""
    receta = None
    for r in recetas:
        if r['id'] == id:
            receta = r.copy()
            receta['categoria_nombre'] = get_categoria_nombre(receta['categoria_id'])
            break
    
    if receta is None:
        return jsonify({'error': 'Receta no encontrada', 'id': id}), 404
    
    return jsonify(receta)

@app.route('/api/categorias/', methods=['GET'])
def api_categorias_listar():
    """API: Listar todas las categorías"""
    return jsonify({
        'total': len(categorias),
        'categorias': categorias
    })

# ============================================================
# MANEJO DE ERRORES
# ============================================================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

# ============================================================
# PUNTO DE ENTRADA
# ============================================================

if __name__ == '__main__':
    print("=" * 50)
    print("🍳 MI RECETARIO DIGITAL - HITO 2")
    print("📌 Datos en MEMORIA (sin base de datos)")
    print("📁 Proyecto: mi_recetario")
    print("=" * 50)
    print(f"📋 Recetas cargadas: {len(recetas)}")
    print(f"📋 Categorías: {len(categorias)}")
    print("")
    print("📌 Servidor corriendo en: http://127.0.0.1:5000")
    print("")
    print("📋 RUTAS DISPONIBLES:")
    print("   GET    /                   - Página de inicio")
    print("   GET    /recetas/           - Lista de recetas (HTML)")
    print("   GET    /recetas/<id>       - Detalle de receta (HTML)")
    print("   GET    /api/recetas/       - API: Lista de recetas (JSON)")
    print("   GET    /api/recetas/<id>   - API: Detalle de receta (JSON)")
    print("   GET    /api/categorias/    - API: Lista de categorías (JSON)")
    print("")
    print("⚠️  Presiona CTRL+C para detener el servidor")
    print("=" * 50)
    
    app.run(debug=True)