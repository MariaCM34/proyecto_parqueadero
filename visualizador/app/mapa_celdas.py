"""
Panel "Mapa del parqueadero" en CustomTkinter.
Celdas como cards redondeadas con icono circular real (CTkFrame corner_radius).
"""

import math
from tkinter import messagebox

import customtkinter as ctk

import tema


class MapaCeldas:
    COLUMNAS = 5

    def __init__(self, parent, capacidad, puerto=5555):
        self.capacidad = capacidad
        self.puerto = puerto
        self.frame = ctk.CTkFrame(
            parent,
            fg_color=tema.COLOR_TARJETA_BG,
            corner_radius=14,
            border_color=tema.COLOR_TARJETA_BORDE,
            border_width=1,
        )
        self._construir_header()
        self._construir_grilla()

    def _construir_header(self):
        header = ctk.CTkFrame(self.frame, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(16, 8))

        izq = ctk.CTkFrame(header, fg_color="transparent")
        izq.pack(side="left")
        ctk.CTkLabel(izq, text="📍",
                     text_color=tema.COLOR_TXT_PRIMARIO,
                     font=(tema.FAMILIA_EMOJI, 14)).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(izq, text="Mapa del parqueadero",
                     text_color=tema.COLOR_TXT_PRIMARIO,
                     font=tema.FUENTE_PANEL_TITULO).pack(side="left")

        der = ctk.CTkFrame(header, fg_color="transparent")
        der.pack(side="right")

        ctk.CTkLabel(der, text="Vista:",
                     text_color=tema.COLOR_TXT_SECUNDARIO,
                     font=tema.FUENTE_PANEL_AUX).pack(side="left", padx=(0, 6))

        self.combo_vista = ctk.CTkComboBox(
            der,
            values=["Todas las celdas", "Solo ocupadas", "Solo libres"],
            state="readonly", width=170, height=30,
            border_color=tema.COLOR_TARJETA_BORDE,
            button_color=tema.COLOR_BTN_PRIMARIO_BG,
            fg_color="white", text_color=tema.COLOR_TXT_PRIMARIO,
            dropdown_fg_color="white",
            dropdown_text_color=tema.COLOR_TXT_PRIMARIO,
            command=lambda _v: None,
        )
        self.combo_vista.set("Todas las celdas")
        self.combo_vista.pack(side="left", padx=(0, 16))

        leyenda = ctk.CTkFrame(der, fg_color="transparent")
        leyenda.pack(side="left", padx=(0, 16))
        self._chip_leyenda(leyenda, "Ocupada", tema.COLOR_KPI_ROJO)
        self._chip_leyenda(leyenda, "Libre", tema.COLOR_KPI_VERDE)

        ctk.CTkButton(
            der, text="🧪  Modo demo",
            fg_color=tema.COLOR_BTN_PRIMARIO_BG,
            hover_color=tema.COLOR_NAV_BG_HOVER,
            text_color="white",
            font=tema.FUENTE_BOTON,
            corner_radius=8, height=32, width=130,
            command=self._mostrar_comando_demo,
        ).pack(side="left")

    def _chip_leyenda(self, parent, texto, color_punto):
        chip = ctk.CTkFrame(parent, fg_color="transparent")
        chip.pack(side="left", padx=4)
        ctk.CTkLabel(chip, text="●", text_color=color_punto,
                     font=(tema.FAMILIA_BASE, 11, "bold")
                     ).pack(side="left", padx=(0, 4))
        ctk.CTkLabel(chip, text=texto,
                     text_color=tema.COLOR_TXT_SECUNDARIO,
                     font=tema.FUENTE_LEYENDA).pack(side="left")

    def _mostrar_comando_demo(self):
        comando = (f".\\build\\src\\cliente\\cliente_generador.exe "
                   f"--puerto {self.puerto} --modo demo "
                   f"--intervalo 2 --max-eventos 10")
        messagebox.showinfo(
            "Modo demo",
            "La GUI no envía placas: las envía ClienteGenerador.exe (C++).\n\n"
            "Abre una segunda terminal y ejecuta:\n\n"
            f"{comando}\n\n"
            "Para probar entre dos PCs, agrega --ip <IP_DEL_SERVIDOR>.",
            parent=self.frame,
        )

    def _construir_grilla(self):
        cont = ctk.CTkFrame(self.frame, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        filas = math.ceil(self.capacidad / self.COLUMNAS)
        self.celdas_ui = []

        for i in range(self.capacidad):
            r = i // self.COLUMNAS
            c = i % self.COLUMNAS
            ui = self._crear_celda(cont, i + 1)
            ui["root"].grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
            self.celdas_ui.append(ui)

        for c in range(self.COLUMNAS):
            cont.grid_columnconfigure(c, weight=1)
        for r in range(filas):
            cont.grid_rowconfigure(r, weight=1)

    def _crear_celda(self, parent, numero):
        # Card con layout grid: row 0 (num + icono), row 1 (placa GRANDE),
        # row 2 (estado pequeno). Icono chico arriba-derecha para no tapar
        # el texto de la placa, que es el elemento visual dominante.
        celda = ctk.CTkFrame(
            parent,
            fg_color=tema.COLOR_CELDA_LIB_BG,
            corner_radius=12,
            border_color=tema.COLOR_CELDA_LIB_BORDE,
            border_width=2,
            width=180, height=170,
        )
        celda.grid_propagate(False)
        celda.grid_columnconfigure(0, weight=1)
        celda.grid_rowconfigure(0, weight=0)
        celda.grid_rowconfigure(1, weight=1)  # la fila de la placa se expande
        celda.grid_rowconfigure(2, weight=0)

        # ---- Row 0: numero (izquierda) + icono chico (derecha) ----
        fila_top = ctk.CTkFrame(celda, fg_color=tema.COLOR_CELDA_LIB_BG)
        fila_top.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 0))
        fila_top.grid_columnconfigure(0, weight=1)

        lbl_num = ctk.CTkLabel(
            fila_top, text=f"{numero:02d}",
            text_color=tema.COLOR_CELDA_LIB_NUM,
            font=tema.FUENTE_CELDA_NUM,
            fg_color=tema.COLOR_CELDA_LIB_BG,
        )
        lbl_num.grid(row=0, column=0, sticky="w")

        circulo = ctk.CTkFrame(
            fila_top, width=30, height=30, corner_radius=15,
            fg_color=tema.COLOR_CELDA_ICONO_BG,
            border_color=tema.COLOR_CELDA_LIB_BORDE,
            border_width=1,
        )
        circulo.grid(row=0, column=1, sticky="e")
        circulo.grid_propagate(False)
        lbl_icono = ctk.CTkLabel(
            circulo, text="🚗",
            text_color=tema.COLOR_CELDA_LIB_ICONO,
            font=(tema.FAMILIA_EMOJI, 12, "bold"),
            fg_color=tema.COLOR_CELDA_ICONO_BG,
        )
        lbl_icono.place(relx=0.5, rely=0.5, anchor="center")

        # ---- Row 1: PLACA grande centrada (elemento dominante) ----
        lbl_placa = ctk.CTkLabel(
            celda, text="Libre",
            text_color=tema.COLOR_CELDA_LIB_PLACA,
            font=(tema.FAMILIA_MONO, 18, "bold"),
            fg_color=tema.COLOR_CELDA_LIB_BG,
        )
        lbl_placa.grid(row=1, column=0, sticky="nsew", pady=(4, 2))

        # ---- Row 2: estado pequeno ----
        lbl_estado = ctk.CTkLabel(
            celda, text="Disponible",
            text_color=tema.COLOR_CELDA_LIB_TXT,
            font=tema.FUENTE_CELDA_ESTADO,
            fg_color=tema.COLOR_CELDA_LIB_BG,
        )
        lbl_estado.grid(row=2, column=0, sticky="ew", pady=(0, 12))

        return {
            "root": celda, "fila_top": fila_top, "num": lbl_num,
            "circulo": circulo, "icono": lbl_icono,
            "placa": lbl_placa, "estado": lbl_estado,
        }

    def refrescar(self, celdas):
        modo_vista = (self.combo_vista.get()
                      if hasattr(self, "combo_vista") else "Todas las celdas")
        for i, ui in enumerate(self.celdas_ui):
            if i >= len(celdas):
                break
            celda = celdas[i]
            ocupada = celda.estaOcupada()

            visible = True
            if modo_vista == "Solo ocupadas" and not ocupada:
                visible = False
            elif modo_vista == "Solo libres" and ocupada:
                visible = False

            if ocupada:
                bg = tema.COLOR_CELDA_OCU_BG
                borde = tema.COLOR_CELDA_OCU_BORDE
                num_fg = tema.COLOR_CELDA_OCU_NUM
                ic_fg = tema.COLOR_CELDA_OCU_ICONO
                placa_fg = tema.COLOR_CELDA_OCU_PLACA
                estado_fg = tema.COLOR_CELDA_OCU_TXT
                placa_txt = celda.getPlaca()
                estado_txt = "Ocupada"
            else:
                bg = tema.COLOR_CELDA_LIB_BG
                borde = tema.COLOR_CELDA_LIB_BORDE
                num_fg = tema.COLOR_CELDA_LIB_NUM
                ic_fg = tema.COLOR_CELDA_LIB_ICONO
                placa_fg = tema.COLOR_CELDA_LIB_PLACA
                estado_fg = tema.COLOR_CELDA_LIB_TXT
                placa_txt = "Libre"
                estado_txt = "Disponible"

            ui["root"].configure(fg_color=bg, border_color=borde)
            ui["fila_top"].configure(fg_color=bg)
            ui["num"].configure(text_color=num_fg, fg_color=bg)
            ui["circulo"].configure(border_color=borde)
            ui["icono"].configure(text_color=ic_fg)
            ui["placa"].configure(text=placa_txt, text_color=placa_fg, fg_color=bg)
            ui["estado"].configure(text=estado_txt, text_color=estado_fg, fg_color=bg)

            if not visible:
                ui["root"].configure(border_color=tema.COLOR_TARJETA_BORDE)
                ui["placa"].configure(text_color=tema.COLOR_TXT_TERCIARIO)
                ui["estado"].configure(text_color=tema.COLOR_TXT_TERCIARIO)
