import os
import pandas as pd

def generate_test_excel():
    """Genera un archivo Excel de prueba con datos ficticios válidos."""
    data = {
        'Folio': [
            'F-10021', 
            'F-10022', 
            'F-10023', 
            'F-10024', 
            'F-10025', 
            'F-10026'
        ],
        'Fecha': [
            '2026-05-20', 
            '2026-05-22', 
            '2026-05-23', 
            '2026-05-25', 
            '2026-05-26', 
            '2026-05-27'
        ],
        'Productos Surtidos': [
            '5x Tornillo hexagonal 3/8; 2x Tuerca de presión; 1x Llave española',
            '1x Taladro percutor Bosch 18V; 2x Baterías de litio 4.0Ah; 1x Juego de brocas para concreto',
            '10x Hojas de sierra caladora; 3x Sargentos de carpintero 12"; 1x Flexómetro 5m',
            '2x Casco de seguridad industrial (Azul); 4x Guantes de nitrilo; 2x Lentes de protección',
            '1x Compresor de aire 24L; 1x Manguera espiral 10m; 1x Pistola sopladora',
            '3x Disco de corte para metal 4.5"; 2x Disco de desbaste; 1x Esmeriladora angular'
        ],
        'Costo Total': [
            1850.50, 
            4320.00, 
            980.75, 
            1250.00, 
            3890.90, 
            2150.25
        ],
        'Vendedor': [
            'Carlos Mendoza', 
            'Diana Laura Ruiz', 
            'Alberto Gómez', 
            'Carlos Mendoza', 
            'Elena Rostova', 
            'Diana Laura Ruiz'
        ]
    }
    
    df = pd.DataFrame(data)
    
    # Ruta de destino
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(base_dir, "pedidos_prueba.xlsx")
    
    try:
        # Guardar en archivo de Excel
        df.to_excel(output_path, index=False, engine='openpyxl')
        print(f"Archivo Excel de prueba creado con éxito en: {output_path}")
        return output_path
    except Exception as e:
        print(f"Error al generar el Excel de prueba: {e}")
        return None

if __name__ == "__main__":
    generate_test_excel()
