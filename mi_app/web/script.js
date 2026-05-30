// NEXUS Client-Side Script Interface

document.addEventListener("DOMContentLoaded", () => {
    // Almacenamiento local para búsquedas en tiempo real
    window.allPedidos = [];
    
    // Elementos del DOM
    const dropzone = document.getElementById("excel-dropzone");
    const fileInput = document.getElementById("excel-file-input");
    const searchInput = document.getElementById("search-input");
    const refreshBtn = document.getElementById("btn-refresh-data");
    const openFolderBtn = document.getElementById("btn-open-folder");
    const pedidosTbody = document.getElementById("pedidos-tbody");
    
    const loadingOverlay = document.getElementById("loading-overlay");
    const loadingText = document.getElementById("loading-text");
    
    // Estadísticas del Dashboard
    const statTotalPedidos = document.getElementById("stat-total-pedidos");
    const statMontoTotal = document.getElementById("stat-monto-total");
    const statVendedores = document.getElementById("stat-vendedores");
    const tableEntriesCount = document.getElementById("table-entries-count");
    const currentDateDisplay = document.getElementById("current-date-display");

    // --- FECHA ACTUAL ---
    setFriendlyDate();

    // --- INICIALIZACIÓN ---
    initApp();

    // --- EVENTOS DEL DROPZONE ---
    
    // Hacer clic en el dropzone abre el selector
    dropzone.addEventListener("click", () => {
        fileInput.click();
    });

    // Detectar selección de archivo
    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) {
            processSelectedFile(e.target.files[0]);
        }
        // Limpiar el input para permitir volver a subir el mismo archivo
        fileInput.value = "";
    });

    // Eventos drag-and-drop
    ["dragenter", "dragover"].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.add("dragover");
        }, false);
    });

    ["dragleave", "drop"].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.remove("dragover");
        }, false);
    });

    dropzone.addEventListener("drop", (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            processSelectedFile(files[0]);
        }
    });

    // --- EVENTOS GENERALES ---

    // Barra de búsqueda en tiempo real
    searchInput.addEventListener("input", (e) => {
        const query = e.target.value.toLowerCase().trim();
        filterPedidos(query);
    });

    // Botón refrescar
    refreshBtn.addEventListener("click", () => {
        refreshBtn.classList.add("icon-spin-hover");
        showLoader("Sincronizando base de datos...");
        setTimeout(() => {
            loadPedidosData();
            refreshBtn.classList.remove("icon-spin-hover");
        }, 300);
    });

    // Botón abrir carpeta de remisiones
    openFolderBtn.addEventListener("click", (e) => {
        e.preventDefault();
        if (typeof eel !== "undefined") {
            eel.open_remisiones_folder()();
            showToast("Directorio Abierto", "Se ha abierto la carpeta local de remisiones.", "info");
        } else {
            showToast("Error de Conexión", "El backend Python no está conectado.", "error");
        }
    });

    // --- FUNCIONES LÓGICAS ---

    function initApp() {
        showLoader("Conectando con base de datos...");
        // Asegurarse de que Eel esté disponible
        if (typeof eel !== "undefined") {
            setTimeout(() => {
                loadPedidosData();
            }, 500);
        } else {
            hideLoader();
            
            // Inyectar pantalla de error premium explicando paso a paso cómo ejecutar la app
            const overlay = document.createElement("div");
            overlay.style.position = "fixed";
            overlay.style.top = "0";
            overlay.style.left = "0";
            overlay.style.width = "100vw";
            overlay.style.height = "100vh";
            overlay.style.backgroundColor = "rgba(15, 23, 42, 0.98)";
            overlay.style.backdropFilter = "blur(10px)";
            overlay.style.display = "flex";
            overlay.style.alignItems = "center";
            overlay.style.justifyContent = "center";
            overlay.style.zIndex = "99999";
            overlay.style.color = "#f8fafc";
            overlay.style.padding = "20px";
            overlay.style.fontFamily = "'Inter', sans-serif";

            overlay.innerHTML = `
                <div style="background-color: #1e293b; padding: 40px; border-radius: 16px; border: 1px solid #334155; max-width: 550px; text-align: center; box-shadow: 0 20px 25px -5px rgba(0,0,0,0.5); animation: toast-slide-in 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards;">
                    <div style="width: 72px; height: 72px; background-color: rgba(239, 68, 68, 0.1); color: #ef4444; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 24px auto;">
                        <svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
                    </div>
                    <h2 style="font-size: 22px; font-weight: 700; margin-bottom: 12px; color: #f8fafc;">Conexión con Python no Detectada</h2>
                    <p style="font-size: 14px; color: #94a3b8; line-height: 1.6; margin-bottom: 24px;">
                        Has abierto el archivo <code style="background-color: #0f172a; padding: 2px 6px; border-radius: 4px; color: #3b82f6; font-family: monospace;">index.html</code> directamente en tu navegador. Para que la aplicación funcione, se conecte con la base de datos de pedidos y genere los PDFs de remisión, es necesario ejecutar el backend en Python.
                    </p>
                    <div style="background-color: #0f172a; border-radius: 8px; padding: 20px; text-align: left; margin-bottom: 24px; border: 1px solid #334155;">
                        <span style="font-size: 11px; text-transform: uppercase; color: #64748b; font-weight: 600; letter-spacing: 0.5px;">Instrucciones para iniciar la App:</span>
                        <ol style="margin-top: 8px; margin-left: 20px; font-size: 13px; color: #cbd5e1; line-height: 1.6;">
                            <li style="margin-bottom: 6px;">Cierra esta pestaña del navegador.</li>
                            <li style="margin-bottom: 6px;">Abre una ventana de terminal, cmd o PowerShell.</li>
                            <li style="margin-bottom: 6px;">Dirígete a la carpeta del proyecto:<br><code style="color: #10b981; font-family: monospace; display: block; background: #1e293b; padding: 4px 8px; border-radius: 4px; margin-top: 4px;">cd "c:\\Proyecto 1\\mi_app"</code></li>
                            <li>Ejecuta el servidor de escritorio con el comando:<br><code style="color: #3b82f6; font-weight: 700; font-family: monospace; display: block; background: #1e293b; padding: 4px 8px; border-radius: 4px; margin-top: 4px;">python app.py</code></li>
                        </ol>
                    </div>
                    <p style="font-size: 12px; color: #64748b; line-height: 1.4;">
                        ¡La ventana de la aplicación de escritorio se abrirá de forma automática y se conectará al instante!
                    </p>
                </div>
            `;
            document.body.appendChild(overlay);
        }
    }

    // Carga de Datos desde SQLite
    function loadPedidosData() {
        if (typeof eel !== "undefined") {
            eel.get_pedidos()((pedidos) => {
                window.allPedidos = pedidos || [];
                renderTable(window.allPedidos);
                calculateDashboardStats(window.allPedidos);
                hideLoader();
            });
        }
    }

    // Calcula y actualiza contadores de estadísticas
    function calculateDashboardStats(pedidos) {
        const total = pedidos.length;
        statTotalPedidos.textContent = total;

        // Calcular costo total
        const monto = pedidos.reduce((acc, curr) => acc + (curr.costo_total || 0), 0);
        statMontoTotal.textContent = formatCurrency(monto);

        // Calcular número de vendedores únicos
        const vendedoresUnicos = new Set(pedidos.map(p => p.vendedor).filter(v => v !== ''));
        statVendedores.textContent = vendedoresUnicos.size;
    }

    // Dibuja las filas de la tabla de pedidos
    function renderTable(pedidos) {
        pedidosTbody.innerHTML = "";

        if (pedidos.length === 0) {
            pedidosTbody.innerHTML = `
                <tr class="empty-row-placeholder">
                    <td colspan="6">
                        <div class="table-empty-state">
                            <i data-lucide="database-backup"></i>
                            <p>No se encontraron registros.</p>
                            <span>Importa un archivo Excel o cambia los filtros de búsqueda.</span>
                        </div>
                    </td>
                </tr>
            `;
            lucide.createIcons();
            tableEntriesCount.textContent = "Mostrando 0 pedidos";
            return;
        }

        pedidos.forEach(pedido => {
            const tr = document.createElement("tr");
            
            // Tratamiento de productos para mostrar vista compacta en tabla si son muchos
            const rawProducts = pedido.productos_surtidos || "";
            const productsList = rawProducts.split(";").map(p => p.trim()).filter(p => p !== "");
            let displayProducts = productsList.slice(0, 3).join("; ");
            if (productsList.length > 3) {
                displayProducts += ` ... (+${productsList.length - 3} más)`;
            }

            tr.innerHTML = `
                <td class="cell-bold">#${pedido.folio}</td>
                <td>${pedido.fecha}</td>
                <td class="cell-muted" title="${rawProducts}">${displayProducts}</td>
                <td class="cell-bold">${formatCurrency(pedido.costo_total)}</td>
                <td>${pedido.vendedor}</td>
                <td style="text-align: center;">
                    <button class="btn btn-action-icon btn-pdf" data-folio="${pedido.folio}" title="Generar remisión en PDF">
                        <i data-lucide="file-text"></i>
                    </button>
                </td>
            `;

            // Evento para el botón PDF
            const pdfBtn = tr.querySelector(".btn-pdf");
            pdfBtn.addEventListener("click", () => {
                triggerPdfGeneration(pedido.folio);
            });

            pedidosTbody.appendChild(tr);
        });

        lucide.createIcons();
        tableEntriesCount.textContent = `Mostrando ${pedidos.length} de ${window.allPedidos.length} pedidos`;
    }

    // Filtrar tabla dinámicamente
    function filterPedidos(query) {
        if (!query) {
            renderTable(window.allPedidos);
            return;
        }

        const filtered = window.allPedidos.filter(p => {
            const folio = String(p.folio).toLowerCase();
            const vendedor = String(p.vendedor).toLowerCase();
            const productos = String(p.productos_surtidos).toLowerCase();
            
            return folio.includes(query) || 
                   vendedor.includes(query) || 
                   productos.includes(query);
        });

        renderTable(filtered);
    }

    // Procesar archivo Excel seleccionado
    function processSelectedFile(file) {
        const ext = file.name.split(".").pop().toLowerCase();
        if (ext !== "xlsx" && ext !== "xls") {
            showToast("Formato Incorrecto", "El archivo debe ser una hoja de Excel (.xlsx o .xls).", "error");
            return;
        }

        showLoader("Leyendo archivo de Excel...");

        const reader = new FileReader();
        reader.onload = function(e) {
            const rawData = e.target.result;
            // Convertir ArrayBuffer a cadena Base64
            const base64Data = arrayBufferToBase64(rawData);

            showLoader("Importando registros a la base de datos...");
            
            if (typeof eel !== "undefined") {
                eel.upload_excel(base64Data, file.name)((response) => {
                    if (response.exito) {
                        // Carga exitosa
                        if (response.insertados > 0) {
                            showToast(
                                "Importación Completada",
                                `Se importaron ${response.insertados} pedidos con éxito.`,
                                "success"
                            );
                        }
                        
                        if (response.duplicados > 0) {
                            showToast(
                                "Registros Omitidos",
                                `Se detectaron y omitieron ${response.duplicados} folios duplicados.`,
                                "warning"
                            );
                        }

                        if (response.errores > 0) {
                            showToast(
                                "Errores Encontrados",
                                `Hubo ${response.errores} registros inválidos en el Excel.`,
                                "error"
                            );
                            console.error("Detalles de errores de formato:", response.detalles_errores);
                        }

                        loadPedidosData(); // Actualizar tabla y estadísticas
                    } else {
                        // Error de validación de columnas o lectura
                        hideLoader();
                        showToast("Fallo al Importar", response.mensaje, "error");
                        console.error("Detalles de fallo:", response.detalles_errores);
                    }
                });
            } else {
                hideLoader();
                showToast("Error de comunicación", "Backend no disponible.", "error");
            }
        };

        reader.onerror = function() {
            hideLoader();
            showToast("Error de lectura", "No se pudo leer el archivo local.", "error");
        };

        reader.readAsArrayBuffer(file);
    }

    // Disparador de generación de PDF
    function triggerPdfGeneration(folio) {
        showLoader(`Generando Remisión #${folio} en PDF...`);
        if (typeof eel !== "undefined") {
            eel.generate_pdf_for_folio(folio)((response) => {
                hideLoader();
                if (response.exito) {
                    showToast(
                        "Remisión Generada",
                        `El PDF para el Folio #${folio} se ha guardado en /remisiones y abierto automáticamente.`,
                        "success"
                    );
                } else {
                    showToast(
                        "Error PDF", 
                        response.mensaje || "Ocurrió un error inesperado al intentar escribir el archivo.", 
                        "error"
                    );
                }
            });
        } else {
            hideLoader();
            showToast("Error de comunicación", "El backend Python no está disponible.", "error");
        }
    }

    // --- HELPERS E INTERFAZ DE TOASTS Y CARGAS ---

    function showLoader(text) {
        loadingText.textContent = text;
        loadingOverlay.style.display = "flex";
    }

    function hideLoader() {
        loadingOverlay.style.display = "none";
    }

    // Sistema dinámico de alertas Toasts
    function showToast(title, message, type = "success") {
        const container = document.getElementById("toast-container");
        
        const toast = document.createElement("div");
        toast.className = `toast toast-${type}`;
        
        let iconName = "check-circle";
        if (type === "error") iconName = "alert-circle";
        else if (type === "warning") iconName = "alert-triangle";
        else if (type === "info") iconName = "info";

        toast.innerHTML = `
            <div class="toast-icon">
                <i data-lucide="${iconName}"></i>
            </div>
            <div class="toast-content">
                <div class="toast-title">${title}</div>
                <div class="toast-message">${message}</div>
            </div>
            <button class="toast-close">
                <i data-lucide="x"></i>
            </button>
        `;
        
        // Manejar cierre con botón
        const closeBtn = toast.querySelector(".toast-close");
        closeBtn.addEventListener("click", () => {
            closeToast(toast);
        });

        container.appendChild(toast);
        lucide.createIcons();

        // Autocerrado después de 6 segundos
        setTimeout(() => {
            if (toast.parentNode) {
                closeToast(toast);
            }
        }, 6000);
    }

    function closeToast(toast) {
        toast.classList.add("toast-closing");
        toast.addEventListener("animationend", () => {
            toast.remove();
        });
    }

    // Formateador de pesos MXN
    function formatCurrency(value) {
        return new Intl.NumberFormat('es-MX', {
            style: 'currency',
            currency: 'MXN'
        }).format(value);
    }

    // Conversión binaria a base64
    function arrayBufferToBase64(buffer) {
        let binary = '';
        const bytes = new Uint8Array(buffer);
        const len = bytes.byteLength;
        for (let i = 0; i < len; i++) {
            binary += String.fromCharCode(bytes[i]);
        }
        return window.btoa(binary);
    }

    // Muestra una fecha amigable en la cabecera
    function setFriendlyDate() {
        const dias = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];
        const meses = [
            "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ];
        
        const now = new Date();
        const diaSemana = dias[now.getDay()];
        const dia = now.getDate();
        const mes = meses[now.getMonth()];
        const año = now.getFullYear();
        
        currentDateDisplay.textContent = `${diaSemana}, ${dia} de ${mes} de ${año}`;
    }
});
