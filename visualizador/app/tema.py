"""
Paleta de colores, tipografias y constantes visuales para la GUI premium.
Centraliza el estilo para que cualquier ajuste visual sea un solo cambio.
"""

# =============== Fondos ===============
COLOR_FONDO_APP        = "#f3f5fa"  # fondo general del area de contenido
COLOR_TARJETA_BG       = "#ffffff"  # cards del cuerpo
COLOR_TARJETA_BORDE    = "#e2e8f0"  # borde sutil de cards

# =============== Sidebar + Header (azul oscuro) ===============
COLOR_NAV_BG           = "#0f172a"  # azul-marino muy oscuro
COLOR_NAV_BG_HOVER     = "#1e293b"
COLOR_NAV_ITEM_ACTIVO  = "#172554"
COLOR_NAV_FG           = "#cbd5e1"
COLOR_NAV_FG_ACTIVO    = "#ffffff"
COLOR_NAV_SUBTITULO    = "#94a3b8"

COLOR_LOGO_BG          = "#1d4ed8"  # cuadro azul del logo
COLOR_LOGO_FG          = "#ffffff"

# =============== Chips del header ===============
COLOR_CHIP_BG          = "#ffffff"
COLOR_CHIP_BORDE       = "#1e293b"
COLOR_CHIP_TXT         = "#0f172a"
COLOR_CHIP_TXT_SUAVE   = "#475569"

# =============== Texto ===============
COLOR_TXT_PRIMARIO     = "#0f172a"
COLOR_TXT_SECUNDARIO   = "#475569"
COLOR_TXT_TERCIARIO    = "#94a3b8"
COLOR_TXT_BLANCO       = "#ffffff"

# =============== Estado del servidor ===============
COLOR_PUNTO_VERDE      = "#22c55e"
COLOR_PUNTO_GRIS       = "#94a3b8"
COLOR_PUNTO_ROJO       = "#ef4444"
COLOR_BG_OK            = "#ecfdf5"

# =============== Celdas del mapa ===============
# Ocupada (rojo/coral suave)
COLOR_CELDA_OCU_BG     = "#fee2e2"
COLOR_CELDA_OCU_BORDE  = "#fca5a5"
COLOR_CELDA_OCU_NUM    = "#7f1d1d"
COLOR_CELDA_OCU_ICONO  = "#dc2626"
COLOR_CELDA_OCU_TXT    = "#7f1d1d"
COLOR_CELDA_OCU_PLACA  = "#0f172a"

# Libre (verde menta suave)
COLOR_CELDA_LIB_BG     = "#dcfce7"
COLOR_CELDA_LIB_BORDE  = "#86efac"
COLOR_CELDA_LIB_NUM    = "#14532d"
COLOR_CELDA_LIB_ICONO  = "#16a34a"
COLOR_CELDA_LIB_TXT    = "#15803d"
COLOR_CELDA_LIB_PLACA  = "#166534"

# Circulo blanco que contiene el icono del auto
COLOR_CELDA_ICONO_BG   = "#ffffff"

# =============== KPI cards ===============
COLOR_KPI_AZUL         = "#2563eb"
COLOR_KPI_AZUL_BG      = "#dbeafe"
COLOR_KPI_ROJO         = "#dc2626"
COLOR_KPI_ROJO_BG      = "#fee2e2"
COLOR_KPI_VERDE        = "#16a34a"
COLOR_KPI_VERDE_BG     = "#dcfce7"
COLOR_KPI_NARANJA      = "#ea580c"
COLOR_KPI_NARANJA_BG   = "#ffedd5"
COLOR_KPI_GRIS         = "#475569"
COLOR_KPI_GRIS_BG      = "#e2e8f0"

# =============== Historial (filas) ===============
COLOR_FILA_ENTRADA_FG  = "#15803d"
COLOR_FILA_SALIDA_FG   = "#ea580c"
COLOR_FILA_RECHAZO_FG  = "#dc2626"

# =============== Tarjeta de ayuda ===============
COLOR_AYUDA_BG         = "#eff6ff"
COLOR_AYUDA_BORDE      = "#bfdbfe"
COLOR_AYUDA_ICONO_BG   = "#dbeafe"
COLOR_AYUDA_ICONO_FG   = "#2563eb"
COLOR_AYUDA_TITULO     = "#1e3a8a"
COLOR_AYUDA_TXT        = "#1e40af"
COLOR_AYUDA_CMD_BG     = "#1e293b"
COLOR_AYUDA_CMD_FG     = "#e2e8f0"

# =============== Boton primario ===============
COLOR_BTN_PRIMARIO_BG  = "#0f172a"
COLOR_BTN_PRIMARIO_FG  = "#ffffff"
COLOR_BTN_SECUND_BG    = "#f1f5f9"
COLOR_BTN_SECUND_FG    = "#0f172a"

# =============== Separadores ===============
COLOR_LINEA_SUTIL      = "#e2e8f0"

# =============== Tipografias ===============
FAMILIA_BASE  = "Segoe UI"
FAMILIA_MONO  = "Consolas"
FAMILIA_EMOJI = "Segoe UI Emoji"

FUENTE_LOGO              = (FAMILIA_BASE, 18, "bold")
FUENTE_TITULO_APP        = (FAMILIA_BASE, 17, "bold")
FUENTE_SUBTITULO_APP     = (FAMILIA_BASE, 10)
FUENTE_CHIP              = (FAMILIA_BASE, 10, "bold")
FUENTE_CHIP_SUAVE        = (FAMILIA_BASE, 10)

FUENTE_SIDEBAR_SECCION   = (FAMILIA_BASE, 9, "bold")
FUENTE_SIDEBAR_ITEM      = (FAMILIA_BASE, 11)
FUENTE_SIDEBAR_ITEM_ON   = (FAMILIA_BASE, 11, "bold")
FUENTE_SIDEBAR_FOOTER    = (FAMILIA_BASE, 9)

FUENTE_PANEL_TITULO      = (FAMILIA_BASE, 12, "bold")
FUENTE_PANEL_AUX         = (FAMILIA_BASE, 10)
FUENTE_LEYENDA           = (FAMILIA_BASE, 9)

FUENTE_CELDA_NUM         = (FAMILIA_BASE, 10, "bold")
FUENTE_CELDA_PLACA       = (FAMILIA_MONO, 15, "bold")
FUENTE_CELDA_ESTADO      = (FAMILIA_BASE, 9)
FUENTE_CELDA_ICONO       = (FAMILIA_EMOJI, 12)

FUENTE_KPI_LBL           = (FAMILIA_BASE, 9)
FUENTE_KPI_VAL           = (FAMILIA_BASE, 20, "bold")

FUENTE_AYUDA_TITULO      = (FAMILIA_BASE, 11, "bold")
FUENTE_AYUDA_BODY        = (FAMILIA_BASE, 10)
FUENTE_AYUDA_CMD         = (FAMILIA_MONO, 9)

FUENTE_TREEVIEW          = (FAMILIA_BASE, 10)
FUENTE_TREEVIEW_HEADER   = (FAMILIA_BASE, 10, "bold")
FUENTE_TREEVIEW_TIPO     = (FAMILIA_BASE, 10, "bold")

FUENTE_BOTON             = (FAMILIA_BASE, 10, "bold")
FUENTE_INPUT             = (FAMILIA_BASE, 10)
