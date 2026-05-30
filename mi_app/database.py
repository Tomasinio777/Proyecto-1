import os
import sqlite3

def get_db_path():
    """Retorna la ruta absoluta del archivo de base de datos."""
    # Obtenemos el directorio donde se encuentra este archivo
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "pedidos.db")

def get_connection():
    """Establece una conexión con la base de datos y activa el soporte para diccionarios."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row  # Permite acceder a columnas por nombre como un diccionario
    return conn

def init_db():
    """Crea la tabla 'pedidos' si no existe."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Crear la tabla de pedidos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folio TEXT UNIQUE NOT NULL,
            fecha TEXT NOT NULL,
            productos_surtidos TEXT NOT NULL,
            costo_total REAL NOT NULL,
            vendedor TEXT NOT NULL,
            estatus TEXT NOT NULL DEFAULT 'Surtido'
        )
    """)
    
    # Índice para búsquedas rápidas por Folio
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_pedidos_folio ON pedidos(folio)")
    
    conn.commit()
    conn.close()

def insert_pedido(folio, fecha, productos, costo, vendedor, estatus='Surtido'):
    """Inserta un único pedido en la base de datos."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO pedidos (folio, fecha, productos_surtidos, costo_total, vendedor, estatus)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (str(folio).strip(), str(fecha).strip(), str(productos).strip(), float(costo), str(vendedor).strip(), str(estatus).strip()))
        conn.commit()
        return True
    except sqlite3.IntegrityError as e:
        # Controlar duplicados (Violación de restricción UNIQUE en folio)
        if "UNIQUE" in str(e).upper() or "UNIQUE constraint failed" in str(e):
            raise ValueError(f"El folio '{folio}' ya existe en la base de datos.")
        raise e
    finally:
        conn.close()

def insert_pedidos_batch(pedidos_list):
    """
    Inserta una lista de pedidos (lista de diccionarios) en una sola transacción.
    Retorna un resumen de la operación: { 'insertados': X, 'duplicados': Y, 'errores': Z }
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    insertados = 0
    duplicados = 0
    errores = 0
    detalles_errores = []
    
    for item in pedidos_list:
        folio = str(item.get('Folio', '')).strip()
        fecha = str(item.get('Fecha', '')).strip()
        productos = str(item.get('Productos Surtidos', '')).strip()
        
        # Intentar convertir Costo Total a float
        try:
            costo = float(item.get('Costo Total', 0))
        except (ValueError, TypeError):
            costo = 0.0
            
        vendedor = str(item.get('Vendedor', '')).strip()
        estatus = str(item.get('Estatus', 'Surtido')).strip()
        
        if not folio:
            errores += 1
            detalles_errores.append("Registro omitido por falta de Folio.")
            continue
            
        try:
            cursor.execute("""
                INSERT INTO pedidos (folio, fecha, productos_surtidos, costo_total, vendedor, estatus)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (folio, fecha, productos, costo, vendedor, estatus))
            insertados += 1
        except sqlite3.IntegrityError as e:
            if "UNIQUE" in str(e).upper() or "UNIQUE constraint failed" in str(e):
                duplicados += 1
            else:
                errores += 1
                detalles_errores.append(f"Error en Folio {folio}: {str(e)}")
        except Exception as e:
            errores += 1
            detalles_errores.append(f"Error general en Folio {folio}: {str(e)}")
            
    conn.commit()
    conn.close()
    
    return {
        'insertados': insertados,
        'duplicados': duplicados,
        'errores': errores,
        'detalles_errores': detalles_errores
    }

def get_all_pedidos():
    """Retorna una lista de todos los pedidos ordenados de forma descendente por id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pedidos ORDER BY id DESC")
    rows = cursor.fetchall()
    
    # Convertimos los objetos sqlite3.Row a diccionarios estándar de Python
    pedidos = [dict(row) for row in rows]
    conn.close()
    return pedidos

def get_pedido_by_folio(folio):
    """Busca y retorna un pedido por su folio. Si no existe, retorna None."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pedidos WHERE folio = ?", (str(folio).strip(),))
    row = cursor.fetchone()
    
    pedido = dict(row) if row else None
    conn.close()
    return pedido
