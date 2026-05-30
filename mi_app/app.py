import os
import sys
import eel
import database
import excel_processor
import pdf_generator

# Inicializar base de datos SQLite
try:
    database.init_db()
except Exception as e:
    print(f"Error al inicializar la base de datos: {e}", file=sys.stderr)

# Inicializar Eel apuntando a la carpeta de interfaz 'web'
base_dir = os.path.dirname(os.path.abspath(__file__))
web_dir = os.path.join(base_dir, "web")
eel.init(web_dir)

# --- EXPOSICIÓN DE FUNCIONES A JAVASCRIPT ---

@eel.expose
def get_pedidos():
    """Retorna la lista completa de pedidos en la base de datos."""
    try:
        return database.get_all_pedidos()
    except Exception as e:
        print(f"Error al obtener pedidos: {e}", file=sys.stderr)
        return []

@eel.expose
def upload_excel(base64_data, filename):
    """
    Recibe los bytes en base64 de un Excel, procesa su contenido,
    guarda pedidos nuevos y descarta duplicados.
    """
    try:
        result = excel_processor.process_excel_base64(base64_data)
        return result
    except Exception as e:
        return {
            'exito': False,
            'mensaje': f"Error crítico al procesar el archivo: {str(e)}",
            'total_filas': 0,
            'insertados': 0,
            'duplicados': 0,
            'errores': 1,
            'detalles_errores': [str(e)]
        }

@eel.expose
def generate_pdf_for_folio(folio):
    """
    Busca un pedido por folio en SQLite, genera una nota de remisión en PDF,
    la guarda en la carpeta /remisiones y la abre automáticamente.
    """
    try:
        pedido = database.get_pedido_by_folio(folio)
        if not pedido:
            return {
                'exito': False,
                'mensaje': f"No se encontró ningún pedido con el Folio #{folio} en la base de datos."
            }
            
        # Generar el PDF usando ReportLab
        pdf_path = pdf_generator.generate_pdf(pedido)
        
        # Abrir el PDF generado de forma automática
        pdf_generator.open_pdf_file(pdf_path)
        
        return {
            'exito': True,
            'mensaje': f"PDF generado con éxito y guardado en {pdf_path}"
        }
    except PermissionError as pe:
        # Controla si el archivo PDF está abierto en otro visor y bloqueado
        return {
            'exito': False,
            'mensaje': str(pe)
        }
    except Exception as e:
        return {
            'exito': False,
            'mensaje': f"Error al generar la remisión PDF: {str(e)}"
        }

@eel.expose
def open_remisiones_folder():
    """Abre la carpeta local de remisiones en el Explorador de Archivos."""
    try:
        pdf_generator.open_pdf_folder()
        return True
    except Exception as e:
        print(f"Error al abrir la carpeta: {e}", file=sys.stderr)
        return False

# --- ARRANQUE DE LA APLICACIÓN DE ESCRITORIO ---

import time

if __name__ == "__main__":
    print("Iniciando servidor de escritorio NEXUS...")
    
    start_time = time.time()
    try:
        # Intentar iniciar en modo Chrome (modo App dedicada y limpia)
        eel.start(
            'index.html', 
            size=(1200, 780), 
            port=0,
            mode='chrome'
        )
    except BaseException as e:
        # Si ocurre cualquier excepción o SystemExit de forma inmediata (menos de 1.5 segundos),
        # es porque falló el arranque en modo Chrome (por ejemplo, por no tener Chrome instalado).
        elapsed = time.time() - start_time
        if elapsed < 1.5:
            print("Chrome no detectado para modo App, reintentando con tu navegador predeterminado...")
            try:
                # Fallback seguro: abre una pestaña en el navegador por defecto (Brave, Edge, Firefox, etc.)
                eel.start(
                    'index.html', 
                    size=(1200, 780), 
                    port=0,
                    mode='default'
                )
            except (SystemExit, MemoryError, KeyboardInterrupt):
                print("Aplicación NEXUS cerrada por el usuario.")
            except Exception as e_inner:
                print(f"Error crítico al iniciar Eel: {e_inner}", file=sys.stderr)
        else:
            # Si el cierre ocurre después, es por el cierre normal de la ventana por parte del usuario
            print("Aplicación NEXUS cerrada por el usuario.")

