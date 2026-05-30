import os
import re
import sys
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

def parse_productos(productos_str):
    """
    Parsea una cadena de productos separados por punto y coma (e.g. "5x Tornillos; 1x Martillo; Clavos")
    y devuelve una lista de tuplas (cantidad, descripcion).
    """
    productos = []
    if not productos_str:
        return [("1", "Sin productos registrados")]
        
    items = [item.strip() for item in productos_str.split(';') if item.strip()]
    
    for item in items:
        # Expresión regular para buscar patrones como "5x Tornillos" o "10 Tornillos" o "3 pzas de madera"
        match = re.match(r'^(\d+)\s*(?:x|pzs|pz|unidades|uds|pzas)?\s+(.*)', item, re.IGNORECASE)
        if match:
            cant = match.group(1)
            desc = match.group(2)
        else:
            # Si no empieza con número, asumimos cantidad 1 y el texto completo como descripción
            cant = "1"
            desc = item
        productos.append((cant, desc))
        
    return productos

def generate_pdf(pedido):
    """
    Genera un PDF elegante y corporativo para un pedido en la carpeta '/remisiones'.
    Retorna la ruta absoluta del archivo generado.
    """
    folio = str(pedido.get('folio', '')).strip()
    fecha = str(pedido.get('fecha', '')).strip()
    productos_surtidos = str(pedido.get('productos_surtidos', '')).strip()
    costo_total = pedido.get('costo_total', 0.0)
    vendedor = str(pedido.get('vendedor', '')).strip()
    estatus = str(pedido.get('estatus', 'Surtido')).strip()
    
    # Crear directorio '/remisiones' si no existe
    base_dir = os.path.dirname(os.path.abspath(__file__))
    remisiones_dir = os.path.join(base_dir, "remisiones")
    os.makedirs(remisiones_dir, exist_ok=True)
    
    pdf_filename = f"remision_{folio}.pdf"
    pdf_path = os.path.join(remisiones_dir, pdf_filename)
    
    # Verificar si el archivo está abierto en otra aplicación
    if os.path.exists(pdf_path):
        try:
            # Intentar renombrar temporalmente el archivo para ver si está bloqueado
            os.rename(pdf_path, pdf_path + ".temp")
            os.rename(pdf_path + ".temp", pdf_path)
        except OSError:
            raise PermissionError(
                f"No se puede generar el archivo '{pdf_filename}'. "
                "Asegúrate de cerrar el PDF en otros programas antes de volver a generarlo."
            )
            
    # Configuración de página y márgenes
    # Letter es de 8.5 x 11 pulgadas (612 x 792 puntos)
    margin = 54 # 0.75 pulgadas (54 puntos)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin
    )
    
    # Paleta de Colores
    PRIMARY_COLOR = HexColor("#0F172A")    # Slate 900 (Negro mate sofisticado)
    SECONDARY_COLOR = HexColor("#3B82F6")  # Blue 500 (Azul vibrante)
    TEXT_COLOR = HexColor("#334155")       # Slate 700 (Gris oscuro)
    LIGHT_BG = HexColor("#F8FAFC")         # Slate 50 (Gris muy claro)
    BORDER_COLOR = HexColor("#E2E8F0")     # Slate 200 (Borde suave)
    WHITE = HexColor("#FFFFFF")
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Modificar estilos existentes para evitar colisiones y añadir interlineado (leading)
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,  # Corrige el encimamiento del título grande
        textColor=PRIMARY_COLOR,
        spaceAfter=4
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,  # Asegura un interlineado correcto para las 2 líneas de datos
        textColor=HexColor("#64748B"),
        spaceAfter=15
    )
    
    section_title = ParagraphStyle(
        'SecTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=PRIMARY_COLOR,
        spaceAfter=8
    )
    
    body_bold = ParagraphStyle(
        'BodyBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=PRIMARY_COLOR
    )
    
    body_normal = ParagraphStyle(
        'BodyNormal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13,
        textColor=TEXT_COLOR
    )
    
    text_right_bold = ParagraphStyle(
        'RightBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=PRIMARY_COLOR,
        alignment=TA_RIGHT
    )
    
    text_right_accent = ParagraphStyle(
        'RightAccent',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=SECONDARY_COLOR,
        alignment=TA_RIGHT
    )
    
    # Contenedor para construir el PDF
    story = []
    
    # --- ENCABEZADO ---
    header_data = [
        [
            Paragraph("SOLUCIONES INDUSTRIALES", title_style),
            Paragraph("NOTA DE REMISIÓN", text_right_bold)
        ],
        [
            Paragraph("Distribución de Materiales & Logística S.A. de C.V.<br/>RFC: SIN090101XYZ • Tel: (55) 1234-5678", subtitle_style),
            Paragraph(f"Folio: <font color='#3B82F6'><b>#{folio}</b></font>", ParagraphStyle('FolioStyle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=14, leading=17, textColor=PRIMARY_COLOR, alignment=TA_RIGHT))
        ]
    ]
    
    header_table = Table(header_data, colWidths=[300, 204])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(header_table)
    
    # Línea divisoria elegante
    divider_data = [[""]]
    divider_table = Table(divider_data, colWidths=[504])
    divider_table.setStyle(TableStyle([
        ('LINEABOVE', (0,0), (-1,-1), 1.5, PRIMARY_COLOR),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(divider_table)
    story.append(Spacer(1, 10))
    
    # --- INFORMACIÓN DEL PEDIDO (VENDEDOR, FECHA) ---
    info_data = [
        [
            Paragraph("<b>INFORMACIÓN DE EMISIÓN</b>", section_title),
            Paragraph("<b>DETALLE DE ENTREGA</b>", section_title)
        ],
        [
            Paragraph(f"<b>Fecha:</b> {fecha}<br/><b>Vendedor:</b> {vendedor}", body_normal),
            Paragraph(f"<b>Estatus:</b> {estatus}<br/><b>Destino:</b> Almacén General de Pedidos", body_normal)
        ]
    ]
    
    info_table = Table(info_data, colWidths=[252, 252])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BG),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
        ('PADDING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (0,0), 10),
        ('TOPPADDING', (1,0), (1,0), 10),
        ('BOTTOMPADDING', (0,0), (0,0), 4),
        ('BOTTOMPADDING', (1,0), (1,0), 4),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 20))
    
    # --- TABLA DE PRODUCTOS ---
    story.append(Paragraph("DETALLE DE PRODUCTOS SURTIDOS", section_title))
    
    # Cabeceras de tabla
    table_content = [
        [
            Paragraph("<b>Cant.</b>", ParagraphStyle('H1', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, textColor=WHITE)),
            Paragraph("<b>Descripción del Artículo</b>", ParagraphStyle('H2', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, textColor=WHITE)),
            Paragraph("<b>Estado</b>", ParagraphStyle('H3', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, textColor=WHITE, alignment=TA_CENTER))
        ]
    ]
    
    # Parsear productos y agregar filas
    productos = parse_productos(productos_surtidos)
    
    for idx, (cant, desc) in enumerate(productos):
        # Alternar color de fondo de las filas
        row_bg = LIGHT_BG if idx % 2 == 0 else WHITE
        
        table_content.append([
            Paragraph(cant, body_normal),
            Paragraph(desc, body_normal),
            Paragraph("Surtido", ParagraphStyle('Surt', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9, textColor=HexColor("#10B981"), alignment=TA_CENTER))
        ])
        
    # Crear la tabla ReportLab con los anchos de columna correctos (total 504 puntos)
    products_table = Table(table_content, colWidths=[60, 364, 80])
    
    # Estilos de la tabla de productos
    table_style_list = [
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
    ]
    
    # Agregar fondos alternos a las filas
    for idx in range(1, len(table_content)):
        bg_col = LIGHT_BG if idx % 2 == 1 else WHITE
        table_style_list.append(('BACKGROUND', (0, idx), (-1, idx), bg_col))
        
    products_table.setStyle(TableStyle(table_style_list))
    story.append(products_table)
    story.append(Spacer(1, 15))
    
    # --- TOTAL ---
    # Formatear el costo
    costo_formateado = f"${costo_total:,.2f} MXN"
    
    total_data = [
        [
            "",
            Paragraph("COSTO TOTAL SURTIDO", text_right_bold),
            Paragraph(costo_formateado, text_right_accent)
        ]
    ]
    total_table = Table(total_data, colWidths=[204, 150, 150])
    total_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(total_table)
    story.append(Spacer(1, 40))
    
    # --- SECCIÓN DE FIRMAS ---
    # Colocamos las firmas al final en un bloque agrupado para que no se separen por salto de página
    firma_recibido = Paragraph(
        "<font color='#64748B'>_______________________________________</font><br/>"
        "<b>RECIBIDO CONFORMIDAD</b><br/>"
        "<font size='8' color='#64748B'>Firma y Nombre del Cliente</font>", 
        ParagraphStyle('Firma1', parent=styles['Normal'], alignment=TA_CENTER, leading=14)
    )
    
    firma_entregado = Paragraph(
        "<font color='#64748B'>_______________________________________</font><br/>"
        "<b>ENTREGADO POR</b><br/>"
        "<font size='8' color='#64748B'>Firma y Sello Soluciones Industriales</font>", 
        ParagraphStyle('Firma2', parent=styles['Normal'], alignment=TA_CENTER, leading=14)
    )
    
    firmas_data = [[firma_recibido, "", firma_entregado]]
    firmas_table = Table(firmas_data, colWidths=[220, 64, 220])
    firmas_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ]))
    
    story.append(KeepTogether([
        firmas_table,
        Spacer(1, 40),
        Paragraph(
            "<font size='8' color='#94A3B8'>Esta nota de remisión certifica que los artículos detallados anteriormente "
            "fueron entregados en perfectas condiciones y bajo los términos acordados. Conserva este documento para "
            "cualquier aclaración o facturación.</font>", 
            ParagraphStyle('NotaPie', parent=styles['Normal'], alignment=TA_CENTER, leading=11)
        )
    ]))
    
    # Generar el documento
    doc.build(story)
    
    return pdf_path

def open_pdf_folder():
    """Abre la carpeta de remisiones en el Explorador de archivos de Windows."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    remisiones_dir = os.path.join(base_dir, "remisiones")
    os.makedirs(remisiones_dir, exist_ok=True)
    if sys.platform == 'win32':
        os.startfile(remisiones_dir)
    elif sys.platform == 'darwin':
        import subprocess
        subprocess.Popen(['open', remisiones_dir])
    else:
        import subprocess
        subprocess.Popen(['xdg-open', remisiones_dir])

def open_pdf_file(pdf_path):
    """Abre el archivo PDF generado en el visor predeterminado del sistema."""
    if os.path.exists(pdf_path):
        if sys.platform == 'win32':
            os.startfile(pdf_path)
        elif sys.platform == 'darwin':
            import subprocess
            subprocess.Popen(['open', pdf_path])
        else:
            import subprocess
            subprocess.Popen(['xdg-open', pdf_path])
