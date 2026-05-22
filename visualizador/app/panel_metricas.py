"""
Panel "Metricas en tiempo real" en CustomTkinter.
10 KPI cards en grilla 5x2 con icono dentro de circulo de color suave.
"""

import customtkinter as ctk

import tema
from utilidades import texto_tipo_evento


class PanelMetricas:
    def __init__(self, parent, capacidad):
        self.capacidad = capacidad
        self.frame = ctk.CTkFrame(
            parent,
            fg_color=tema.COLOR_TARJETA_BG,
            corner_radius=14,
            border_color=tema.COLOR_TARJETA_BORDE,
            border_width=1,
        )
        self._construir_header()
        self._construir_kpis()

    def _construir_header(self):
        header = ctk.CTkFrame(self.frame, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(16, 10))
        ctk.CTkLabel(header, text="📊",
                     text_color=tema.COLOR_TXT_PRIMARIO,
                     font=(tema.FAMILIA_EMOJI, 13)).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(header, text="Métricas en tiempo real",
                     text_color=tema.COLOR_TXT_PRIMARIO,
                     font=tema.FUENTE_PANEL_TITULO).pack(side="left")

    def _construir_kpis(self):
        cont = ctk.CTkFrame(self.frame, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        kpis = [
            ("capacidad",   "Capacidad total",   "👥", tema.COLOR_KPI_AZUL,    tema.COLOR_KPI_AZUL_BG),
            ("ocupadas",    "Celdas ocupadas",   "🚗", tema.COLOR_KPI_ROJO,    tema.COLOR_KPI_ROJO_BG),
            ("libres",      "Celdas libres",     "🅿", tema.COLOR_KPI_VERDE,   tema.COLOR_KPI_VERDE_BG),
            ("porcentaje",  "Ocupación",         "◐",  tema.COLOR_KPI_NARANJA, tema.COLOR_KPI_NARANJA_BG),
            ("total",       "Total de eventos",  "📅", tema.COLOR_KPI_AZUL,    tema.COLOR_KPI_AZUL_BG),
            ("entradas",    "Entradas",          "↑",  tema.COLOR_KPI_VERDE,   tema.COLOR_KPI_VERDE_BG),
            ("salidas",     "Salidas",           "↓",  tema.COLOR_KPI_AZUL,    tema.COLOR_KPI_AZUL_BG),
            ("rechazos",    "Rechazos",          "✕",  tema.COLOR_KPI_ROJO,    tema.COLOR_KPI_ROJO_BG),
            ("ultima_placa","Última placa",      "▦",  tema.COLOR_KPI_GRIS,    tema.COLOR_KPI_GRIS_BG),
            ("ultimo_tipo", "Último evento",     "↗",  tema.COLOR_KPI_AZUL,    tema.COLOR_KPI_AZUL_BG),
        ]

        self.vals = {}
        self.aux  = {}

        for idx, (clave, etiqueta, icono, color_fg, color_bg) in enumerate(kpis):
            r = idx // 2
            c = idx % 2
            tarjeta, lbl_val, lbl_aux = self._tarjeta_kpi(
                cont, etiqueta, icono, color_fg, color_bg
            )
            tarjeta.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
            self.vals[clave] = lbl_val
            self.aux[clave] = lbl_aux

        for c in range(2):
            cont.grid_columnconfigure(c, weight=1, uniform="kpi")
        for r in range(5):
            cont.grid_rowconfigure(r, weight=1)

        # Valores iniciales
        self.vals["capacidad"].configure(text=str(self.capacidad))
        self.vals["ocupadas"].configure(text="0")
        self.vals["libres"].configure(text=str(self.capacidad))
        self.vals["porcentaje"].configure(text="0%")
        self.vals["total"].configure(text="0")
        self.vals["entradas"].configure(text="0")
        self.vals["salidas"].configure(text="0")
        self.vals["rechazos"].configure(text="0")
        self.vals["ultima_placa"].configure(text="—")
        self.vals["ultimo_tipo"].configure(text="—")

    def _tarjeta_kpi(self, parent, etiqueta, icono, color_fg, color_bg):
        tarjeta = ctk.CTkFrame(
            parent, fg_color="white",
            corner_radius=12,
            border_color=tema.COLOR_TARJETA_BORDE,
            border_width=1,
            width=170, height=82,
        )
        tarjeta.grid_propagate(False)

        # Tile circular (CTkFrame con corner_radius = mitad de width)
        tile = ctk.CTkFrame(
            tarjeta, width=46, height=46, corner_radius=23,
            fg_color=color_bg,
        )
        tile.place(x=12, rely=0.5, anchor="w")
        tile.pack_propagate(False)
        ctk.CTkLabel(
            tile, text=icono, text_color=color_fg,
            font=(tema.FAMILIA_EMOJI, 14, "bold"),
            fg_color="transparent",
        ).place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(tarjeta, fg_color="transparent")
        info.place(x=66, rely=0.5, anchor="w")

        ctk.CTkLabel(info, text=etiqueta,
                     text_color=tema.COLOR_TXT_SECUNDARIO,
                     font=tema.FUENTE_KPI_LBL,
                     anchor="w").pack(anchor="w")
        lbl_val = ctk.CTkLabel(info, text="—",
                               text_color=color_fg,
                               font=tema.FUENTE_KPI_VAL,
                               anchor="w")
        lbl_val.pack(anchor="w")
        lbl_aux = ctk.CTkLabel(info, text="",
                               text_color=tema.COLOR_TXT_TERCIARIO,
                               font=tema.FUENTE_LEYENDA,
                               anchor="w")
        lbl_aux.pack(anchor="w")

        return tarjeta, lbl_val, lbl_aux

    def refrescar(self, gestor, historial, pc):
        cap = gestor.capacidadTotal()
        ocu = gestor.ocupacionActual()
        libres = cap - ocu
        pct = (ocu * 100 // cap) if cap > 0 else 0

        self.vals["capacidad"].configure(text=str(cap))
        self.vals["ocupadas"].configure(text=str(ocu))
        self.vals["libres"].configure(text=str(libres))
        self.vals["porcentaje"].configure(text=f"{pct}%")

        total = len(historial)
        entradas = salidas = rechazos = 0
        ultimo = None
        for i in range(total):
            ev = historial[i]
            t = ev.getTipo()
            if t == pc.TipoEvento_Entrada:
                entradas += 1
            elif t == pc.TipoEvento_Salida:
                salidas += 1
            elif t == pc.TipoEvento_Rechazado:
                rechazos += 1
            ultimo = ev

        self.vals["total"].configure(text=str(total))
        self.vals["entradas"].configure(text=str(entradas))
        self.vals["salidas"].configure(text=str(salidas))
        self.vals["rechazos"].configure(text=str(rechazos))

        if ultimo is not None:
            self.vals["ultima_placa"].configure(text=ultimo.getPlaca())
            tipo = texto_tipo_evento(ultimo.getTipo(), pc)
            self.vals["ultimo_tipo"].configure(text=tipo)
            self.aux["ultimo_tipo"].configure(text=ultimo.getHora().split(" ")[-1])
        else:
            self.vals["ultima_placa"].configure(text="—")
            self.vals["ultimo_tipo"].configure(text="—")
            self.aux["ultimo_tipo"].configure(text="")
