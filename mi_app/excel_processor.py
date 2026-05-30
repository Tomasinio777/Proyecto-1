import base64
import io
import pandas as pd
import database

def process_excel_base64(base64_str):
    """
    Decodifica una cadena en base64 de un archivo Excel, valida su estructura y
    guarda los registros en la base de datos a través de database.py.
    
    Retorna un diccionario de resumen:
    {
        'exito': bool,
        'mensaje': str,
        'total_filas': int,
        'insertados': int,
        'duplicados': int,
        'errores': int,
        'detalles_errores': list
    }
    """
    try:
        # Decodificar el archivo Base64
        excel_bytes = base64.b64decode(base64_str)
        buffer = io.BytesIO(excel_bytes)
        
        # Intentar leer el archivo con Pandas.
        # Soporta tanto .xlsx (openpyxl) como .xls (xlrd)
        df = pd.read_excel(buffer)
    except Exception as e:
        return {
            'exito': False,
            'mensaje': f"No se pudo leer el archivo de Excel. Asegúrate de que no esté corrupto. Error original: {str(e)}",
            'total_filas': 0,
            'insertados': 0,
            'duplicados': 0,
            'errores': 0,
            'detalles_errores': [str(e)]
        }
        
    # Columnas requeridas por el sistema
    required_cols = ['Folio', 'Fecha', 'Productos Surtidos', 'Costo Total', 'Vendedor']
    
    # Validar presencia de columnas
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        cols_found = ", ".join(df.columns.tolist())
        cols_missing = ", ".join(missing_cols)
        return {
            'exito': False,
            'mensaje': f"Estructura de Excel inválida. Faltan las siguientes columnas requeridas: [{cols_missing}]. Columnas encontradas: [{cols_found}]",
            'total_filas': len(df) if 'df' in locals() else 0,
            'insertados': 0,
            'duplicados': 0,
            'errores': 0,
            'detalles_errores': [f"Columnas faltantes: {missing_cols}"]
        }
        
    # Limpieza de datos
    df = df.copy()
    
    # 1. Rellenar vacíos
    df['Folio'] = df['Folio'].fillna('').astype(str).str.strip()
    df['Productos Surtidos'] = df['Productos Surtidos'].fillna('').astype(str).str.strip()
    df['Vendedor'] = df['Vendedor'].fillna('').astype(str).str.strip()
    
    # 2. Formatear Fecha
    # Intentar parsear las fechas. Si es Timestamp de pandas, convertir a string YYYY-MM-DD
    parsed_dates = []
    for idx, row in df.iterrows():
        raw_date = row['Fecha']
        if pd.isna(raw_date):
            parsed_dates.append('')
        elif isinstance(raw_date, pd.Timestamp):
            parsed_dates.append(raw_date.strftime('%Y-%m-%d'))
        else:
            # Intentar convertir a fecha
            try:
                dt = pd.to_datetime(raw_date)
                if pd.isna(dt):
                    parsed_dates.append(str(raw_date).strip())
                else:
                    parsed_dates.append(dt.strftime('%Y-%m-%d'))
            except Exception:
                parsed_dates.append(str(raw_date).strip())
    df['Fecha'] = parsed_dates
    
    # 3. Limpiar Costo Total
    df['Costo Total'] = pd.to_numeric(df['Costo Total'], errors='coerce').fillna(0.0)
    
    # Convertir el DataFrame limpio a una lista de diccionarios
    pedidos_a_insertar = []
    filas_invalidas = 0
    detalles_invalidos = []
    
    for idx, row in df.iterrows():
        folio = row['Folio']
        fecha = row['Fecha']
        productos = row['Productos Surtidos']
        costo = row['Costo Total']
        vendedor = row['Vendedor']
        
        # Validar fila
        if not folio:
            filas_invalidas += 1
            detalles_invalidos.append(f"Fila {idx + 2}: El Folio está vacío.")
            continue
        if not fecha:
            filas_invalidas += 1
            detalles_invalidos.append(f"Fila {idx + 2} (Folio {folio}): La Fecha está vacía.")
            continue
        if not productos:
            filas_invalidas += 1
            detalles_invalidos.append(f"Fila {idx + 2} (Folio {folio}): Los Productos Surtidos están vacíos.")
            continue
        if not vendedor:
            filas_invalidas += 1
            detalles_invalidos.append(f"Fila {idx + 2} (Folio {folio}): El Vendedor está vacío.")
            continue
            
        pedidos_a_insertar.append({
            'Folio': folio,
            'Fecha': fecha,
            'Productos Surtidos': productos,
            'Costo Total': costo,
            'Vendedor': vendedor,
            'Estatus': 'Surtido'
        })
        
    # Enviar a la base de datos
    resumen_db = database.insert_pedidos_batch(pedidos_a_insertar)
    
    total_procesados = len(df)
    total_exitosos = resumen_db['insertados']
    total_duplicados = resumen_db['duplicados']
    total_errores = resumen_db['errores'] + filas_invalidas
    
    todos_los_errores = detalles_invalidos + resumen_db['detalles_errores']
    
    mensaje = f"Proceso finalizado. Se importaron {total_exitosos} pedidos nuevos."
    if total_duplicados > 0:
        mensaje += f" {total_duplicados} pedidos duplicados fueron omitidos automáticamente."
    if total_errores > 0:
        mensaje += f" Se encontraron {total_errores} errores en el formato de los datos."
        
    return {
        'exito': True,
        'mensaje': mensaje,
        'total_filas': total_procesados,
        'insertados': total_exitosos,
        'duplicados': total_duplicados,
        'errores': total_errores,
        'detalles_errores': todos_los_errores
    }
