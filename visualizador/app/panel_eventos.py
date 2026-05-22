"""
Panel "Historial de eventos" en CustomTkinter.
Toolbar: titulo, CTkEntry buscador, CTkComboBox filtro Hoy, CTkButton Exportar.
Tabla: ttk.Treeview estilizado para tema claro (CTk no trae tabla nativa).
"""

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

import tema


class PanelEventos:
    def __init__(self, parent, on_exportar=None):
        self.on_exportar = on_exportar
        self._eventos_cache = []
        self._busqueda = ""
        self._listo = False
        self.empty_label = None

        self.frame = ctk.CTkFrame(
            parent,
            fg_color=tema.COLOR_TARJETA_BG,
            corner_radius=14,
            border_color=tema.COLOR_TARJETA_BORDE,
            border_width=1,
        )
        self._construir()
        self._listo = True

    def _construir(self):
        self._construir_toolbar()
        self._construir_tabla()

    def _construir_toolbar(self):
        toolbar = ctk.CTkFrame(self.frame, fg_color="transparent")
        toolbar.pack(fill="x", padx=18, pady=(16, 10))

        izq = ctk.CTkFrame(toolbar, fg_color="transparent")
        izq.pack(side="left")
        ctk.CTkLabel(izq, text="📋",
                     text_color=tema.COLOR_TXT_PRIMARIO,
                     font=(tema.FAMILIA_EMOJI, 13)).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(izq, text="Historial de eventos",
                     text_color=tema.COLOR_TXT_PRIMARIO,
                     font=tema.FUENTE_PANEL_TITULO).pack(side="left")

        der = ctk.CTkFrame(toolbar, fg_color="transparent")
        der.pack(side="right")

        # Buscador
        self.entry_buscar = ctk.CTkEntry(
            der, placeholder_text="🔍  Buscar por placa...",
            width=220, height=32,
            border_color=tema.COLOR_TARJETA_BORDE,
            fg_color="white", text_color=tema.COLOR_TXT_PRIMARIO,
            corner_radius=8, font=tema.FUENTE_INPUT,
        )
        self.entry_buscar.pack(side="left", padx=(0, 8))
        self.entry_buscar.bind("<KeyRelease>", lambda _e: self._on_buscar())

        # Filtro "Hoy" decorativo
        self.combo_hoy = ctk.CTkComboBox(
            der, values=["Hoy", "Toda la sesión"],
            state="readonly", width=140, height=32,
            border_color=tema.COLOR_TARJETA_BORDE,
            button_color=tema.COLOR_BTN_PRIMARIO_BG,
            fg_color="white", text_color=tema.COLOR_TXT_PRIMARIO,
            dropdown_fg_color="white",
            dropdown_text_color=tema.COLOR_TXT_PRIMARIO,
            command=lambda _v: None,
        )
        self.combo_hoy.set("Hoy")
        self.combo_hoy.pack(side="left", padx=(0, 8))

        self.btn_exportar = ctk.CTkButton(
            der, text="↓  Exportar CSV",
            fg_color=tema.COLOR_BTN_PRIMARIO_BG,
            hover_color=tema.COLOR_NAV_BG_HOVER,
            text_color="white", font=tema.FUENTE_BOTON,
            corner_radius=8, height=32, width=150,
            command=self._click_exportar,
        )
        self.btn_exportar.pack(side="left")

    def _construir_tabla(self):
        # Wrapper CTk con fondo blanco; Treeview adentro (estilizado).
        cuerpo = ctk.CTkFrame(self.frame, fg_color=tema.COLOR_TARJETA_BG,
                              corner_radius=10)
        cuerpo.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        estilo = ttk.Style()
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure(
            "Premium.Treeview",
            font=tema.FUENTE_TREEVIEW, rowheight=30,
            background=tema.COLOR_TARJETA_BG,
            fieldbackground=tema.COLOR_TARJETA_BG,
            foreground=tema.COLOR_TXT_PRIMARIO,
            bordercolor=tema.COLOR_TARJETA_BORDE, borderwidth=0,
        )
        estilo.configure(
            "Premium.Treeview.Heading",
            font=tema.FUENTE_TREEVIEW_HEADER,
            background=tema.COLOR_TARJETA_BG,
            foreground=tema.COLOR_TXT_SECUNDARIO,
            relief="flat", borderwidth=0,
        )
        estilo.map("Premium.Treeview.Heading",
                   background=[("active", tema.COLOR_TARJETA_BG)])
        estilo.map("Premium.Treeview",
                   background=[("selected", tema.COLOR_KPI_AZUL_BG)],
                   foreground=[("selected", tema.COLOR_TXT_PRIMARIO)])

        cols = ("hora", "placa", "tipo", "celda", "observacion")
        self.tree = ttk.Treeview(
            cuerpo, columns=cols, show="headings",
            style="Premium.Treeview", height=8,
        )

        self.tree.heading("hora", text="Hora")
        self.tree.heading("placa", text="Placa")
        self.tree.heading("tipo", text="Tipo")
        self.tree.heading("celda", text="Celda")
        self.tree.heading("observacion", text="Observación")

        self.tree.column("hora", width=220, anchor="w")
        self.tree.column("placa", width=120, anchor="w")
        self.tree.column("tipo", width=140, anchor="w")
        self.tree.column("celda", width=70, anchor="center")
        self.tree.column("observacion", width=320, anchor="w")

        vsb = ttk.Scrollbar(cuerpo, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.tag_configure("entrada",
                                 foreground=tema.COLOR_FILA_ENTRADA_FG,
                                 font=tema.FUENTE_TREEVIEW_TIPO)
        self.tree.tag_configure("salida",
                                 foreground=tema.COLOR_FILA_SALIDA_FG,
                                 font=tema.FUENTE_TREEVIEW_TIPO)
        self.tree.tag_configure("rechazo",
                                 foreground=tema.COLOR_FILA_RECHAZO_FG,
                                 font=tema.FUENTE_TREEVIEW_TIPO)
        self.tree.tag_configure("par", background="#fafafa")

        # Empty state: label flotante sobre el cuerpo.
        self.empty_label = ctk.CTkLabel(
            cuerpo,
            text="Ejecuta el cliente para comenzar a recibir placas.",
            text_color=tema.COLOR_TXT_TERCIARIO,
            font=tema.FUENTE_PANEL_AUX,
            fg_color="transparent",
        )
        self.empty_label.place(relx=0.5, rely=0.5, anchor="center")

    def _click_exportar(self):
        if self.on_exportar is not None:
            self.on_exportar()

    def _on_buscar(self):
        if not self._listo or not hasattr(self, "tree"):
            return
        valor = self.entry_buscar.get() if hasattr(self, "entry_buscar") else ""
        self._busqueda = valor.strip().upper()
        self._repintar_tabla()

    def _repintar_tabla(self):
        for hijo in self.tree.get_children():
            self.tree.delete(hijo)
        for idx, fila in enumerate(self._eventos_cache):
            if self._busqueda and self._busqueda not in fila["placa"].upper():
                continue
            tag_par = "par" if idx % 2 == 0 else ""
            self.tree.insert(
                "", "end",
                values=(fila["hora"], fila["placa"], "● " + fila["tipo"],
                        fila["celda"], fila["observacion"]),
                tags=(fila["tag"], tag_par),
            )
        hijos = self.tree.get_children()
        if hijos:
            self.tree.see(hijos[-1])

    def agregar_nuevos(self, historial, desde_indice, pc):
        total = len(historial)
        for i in range(desde_indice, total):
            ev = historial[i]
            t = ev.getTipo()
            if t == pc.TipoEvento_Entrada:
                tipo_txt = "Entrada"
                obs = f"Ocupa celda {ev.getNumeroCelda()}"
                tag = "entrada"
                celda_txt = str(ev.getNumeroCelda())
            elif t == pc.TipoEvento_Salida:
                tipo_txt = "Salida"
                obs = f"Libera celda {ev.getNumeroCelda()}"
                tag = "salida"
                celda_txt = str(ev.getNumeroCelda())
            elif t == pc.TipoEvento_Rechazado:
                tipo_txt = "Rechazado"
                obs = "Parqueadero lleno"
                tag = "rechazo"
                celda_txt = "—"
            else:
                tipo_txt = "?"
                obs = ""
                tag = ""
                celda_txt = "—"

            self._eventos_cache.append({
                "hora": ev.getHora(), "placa": ev.getPlaca(),
                "tipo": tipo_txt, "celda": celda_txt,
                "observacion": obs, "tag": tag,
            })

        if self._eventos_cache and self.empty_label is not None:
            try:
                self.empty_label.place_forget()
            except tk.TclError:
                pass
            self.empty_label = None
        self._repintar_tabla()
