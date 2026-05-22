"""
Ventana principal del visualizador en CustomTkinter (dashboard premium).
"""

from datetime import datetime
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

import tema
from mapa_celdas import MapaCeldas
from panel_metricas import PanelMetricas
from panel_eventos import PanelEventos
from utilidades import exportar_historial_csv


class VentanaPrincipal:
    INTERVALO_REFRESCO_MS = 300
    SIDEBAR_ANCHO = 210
    HEADER_ALTO = 88
    COLUMNA_DERECHA_ANCHO = 400

    def __init__(self, root, pc, capacidad, puerto):
        self.root = root
        self.pc = pc
        self.capacidad = capacidad
        self.puerto = puerto
        self.host = "127.0.0.1"
        self.ultimo_total_eventos = 0
        self.ultima_actualizacion = None
        self._cerrando = False
        self._refresco_id = None

        self.gestor = pc.GestorParqueadero(capacidad)
        self.servidor = pc.ServidorParqueadero(puerto, self.gestor)

        self._configurar_ventana()
        self._construir_sidebar()
        self._construir_main()
        self._iniciar_servidor()
        self._programar_refresco()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            lambda: self.cerrar(mostrar_resumen=True),
        )

    def _configurar_ventana(self):
        self.root.title("Sistema Inteligente de Parqueadero")
        self.root.geometry("1520x920")
        self.root.minsize(1320, 800)
        try:
            self.root.configure(fg_color=tema.COLOR_FONDO_APP)
        except Exception:
            pass

    # =============== SIDEBAR ===============
    def _construir_sidebar(self):
        side = ctk.CTkFrame(
            self.root, fg_color=tema.COLOR_NAV_BG,
            corner_radius=0, width=self.SIDEBAR_ANCHO,
        )
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        # Marca
        marca_row = ctk.CTkFrame(side, fg_color="transparent")
        marca_row.pack(fill="x", padx=16, pady=(18, 22))
        logo = ctk.CTkFrame(
            marca_row, width=44, height=44, corner_radius=10,
            fg_color=tema.COLOR_LOGO_BG,
        )
        logo.pack(side="left")
        logo.pack_propagate(False)
        ctk.CTkLabel(
            logo, text="P", text_color="white",
            font=tema.FUENTE_LOGO, fg_color="transparent",
        ).place(relx=0.5, rely=0.5, anchor="center")
        bloque = ctk.CTkFrame(marca_row, fg_color="transparent")
        bloque.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(
            bloque, text="Parqueadero",
            text_color=tema.COLOR_NAV_FG_ACTIVO,
            font=(tema.FAMILIA_BASE, 12, "bold"),
        ).pack(anchor="w")
        ctk.CTkLabel(
            bloque, text="Premium",
            text_color=tema.COLOR_NAV_SUBTITULO,
            font=(tema.FAMILIA_BASE, 9),
        ).pack(anchor="w")

        items = [
            ("Dashboard",     "▤", True),
            ("Mapa",          "📍", False),
            ("Eventos",       "📋", False),
            ("Reportes",      "📊", False),
            ("Configuración", "⚙", False),
            ("Ayuda",         "ⓘ", False),
        ]
        for texto, icono, activo in items:
            self._item_sidebar(side, texto, icono, activo)

        # Footer: ejecución local
        footer = ctk.CTkFrame(
            side, fg_color=tema.COLOR_NAV_ITEM_ACTIVO,
            corner_radius=10,
        )
        footer.pack(side="bottom", fill="x", padx=12, pady=14)

        fila = ctk.CTkFrame(footer, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(
            fila, text=">_",
            text_color=tema.COLOR_NAV_FG_ACTIVO,
            font=(tema.FAMILIA_MONO, 10, "bold"),
        ).pack(side="left")
        ctk.CTkLabel(
            fila, text="Ejecución local",
            text_color=tema.COLOR_NAV_FG_ACTIVO,
            font=(tema.FAMILIA_BASE, 9, "bold"),
        ).pack(side="left", padx=(6, 0))

        ctk.CTkLabel(
            footer, text="localhost",
            text_color=tema.COLOR_NAV_SUBTITULO,
            font=(tema.FAMILIA_BASE, 9),
        ).pack(anchor="w", padx=12)

        host_row = ctk.CTkFrame(footer, fg_color="transparent")
        host_row.pack(fill="x", padx=12, pady=(0, 10))
        ctk.CTkLabel(
            host_row, text=f"{self.host}:{self.puerto}",
            text_color=tema.COLOR_NAV_FG_ACTIVO,
            font=(tema.FAMILIA_MONO, 9),
        ).pack(side="left")
        self.punto_footer = ctk.CTkLabel(
            host_row, text="●",
            text_color=tema.COLOR_PUNTO_GRIS,
            font=(tema.FAMILIA_BASE, 10),
        )
        self.punto_footer.pack(side="right")

    def _item_sidebar(self, parent, texto, icono, activo):
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="x", padx=10, pady=2)

        if activo:
            accent = ctk.CTkFrame(
                wrap, fg_color=tema.COLOR_KPI_AZUL,
                width=3, corner_radius=2,
            )
            accent.pack(side="left", fill="y", padx=(0, 4), pady=2)
            item_bg = tema.COLOR_NAV_ITEM_ACTIVO
            fg = tema.COLOR_NAV_FG_ACTIVO
            fuente = tema.FUENTE_SIDEBAR_ITEM_ON
        else:
            item_bg = "transparent"
            fg = tema.COLOR_NAV_FG
            fuente = tema.FUENTE_SIDEBAR_ITEM

        item = ctk.CTkFrame(
            wrap, fg_color=item_bg, corner_radius=8, height=36,
        )
        item.pack(side="left", fill="both", expand=True)
        item.pack_propagate(False)
        ctk.CTkLabel(
            item, text=icono, text_color=fg,
            font=(tema.FAMILIA_EMOJI, 12),
            fg_color="transparent",
        ).pack(side="left", padx=(10, 6))
        ctk.CTkLabel(
            item, text=texto, text_color=fg, font=fuente,
            fg_color="transparent",
        ).pack(side="left")

    # =============== MAIN ===============
    def _construir_main(self):
        main = ctk.CTkFrame(self.root, fg_color=tema.COLOR_FONDO_APP,
                             corner_radius=0)
        main.pack(side="left", fill="both", expand=True)
        self._construir_header(main)
        self._construir_body(main)

    def _construir_header(self, parent):
        header = ctk.CTkFrame(
            parent, fg_color=tema.COLOR_NAV_BG,
            corner_radius=0, height=self.HEADER_ALTO,
        )
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        izq = ctk.CTkFrame(header, fg_color="transparent")
        izq.pack(side="left", padx=24, pady=14)
        ctk.CTkLabel(
            izq, text="Sistema Inteligente de Parqueadero",
            text_color=tema.COLOR_NAV_FG_ACTIVO,
            font=tema.FUENTE_TITULO_APP,
        ).pack(anchor="w")
        ctk.CTkLabel(
            izq,
            text="Cliente C++  ·  Servidor C++  ·  SWIG  ·  Visualizador Python",
            text_color=tema.COLOR_NAV_SUBTITULO,
            font=tema.FUENTE_SUBTITULO_APP,
        ).pack(anchor="w", pady=(4, 0))

        der = ctk.CTkFrame(header, fg_color="transparent")
        der.pack(side="right", padx=24, pady=20)

        # Chip 1: estado
        self.chip_estado_pt, self.chip_estado_lbl = self._chip(
            der, dot_color=tema.COLOR_PUNTO_GRIS, icono=None,
            texto="Servidor iniciando...",
            color_texto=tema.COLOR_PUNTO_VERDE, negrita=True,
        )

        # Chip 2: host
        _, self.chip_host_lbl = self._chip(
            der, dot_color=None, icono="🖥",
            texto=f"localhost / {self.host}:{self.puerto}",
            color_texto=tema.COLOR_CHIP_TXT, negrita=False,
        )

        # Chip 3: capacidad
        _, self.chip_capacidad_lbl = self._chip(
            der, dot_color=None, icono="👥",
            texto=f"Capacidad: {self.capacidad}",
            color_texto=tema.COLOR_CHIP_TXT, negrita=True,
        )

    def _chip(self, parent, dot_color, icono, texto, color_texto, negrita):
        chip = ctk.CTkFrame(
            parent, fg_color="white", corner_radius=10,
            border_color=tema.COLOR_TARJETA_BORDE, border_width=1,
        )
        chip.pack(side="left", padx=4)
        punto_lbl = None
        if dot_color is not None:
            punto_lbl = ctk.CTkLabel(
                chip, text="●", text_color=dot_color,
                font=(tema.FAMILIA_BASE, 12, "bold"),
                fg_color="transparent",
            )
            punto_lbl.pack(side="left", padx=(12, 4), pady=6)
        if icono is not None:
            ctk.CTkLabel(
                chip, text=icono,
                text_color=tema.COLOR_CHIP_TXT_SUAVE,
                font=(tema.FAMILIA_EMOJI, 11),
                fg_color="transparent",
            ).pack(side="left",
                   padx=(12 if dot_color is None else 4, 4),
                   pady=6)
        font = (tema.FAMILIA_BASE, 10, "bold") if negrita else (tema.FAMILIA_BASE, 10)
        lbl = ctk.CTkLabel(
            chip, text=texto, text_color=color_texto, font=font,
            fg_color="transparent",
        )
        lbl.pack(side="left", padx=(4, 14), pady=6)
        return punto_lbl, lbl

    def _construir_body(self, parent):
        body = ctk.CTkFrame(parent, fg_color="transparent")
        body.pack(side="top", fill="both", expand=True, padx=18, pady=18)

        self.mapa = MapaCeldas(body, self.capacidad, puerto=self.puerto)
        self.mapa.frame.grid(row=0, column=0, sticky="nsew",
                              padx=(0, 12), pady=(0, 12))

        self.metricas = PanelMetricas(body, self.capacidad)
        self.metricas.frame.grid(row=0, column=1, sticky="nsew", pady=(0, 12))

        self.eventos = PanelEventos(body, on_exportar=self._exportar_csv)
        self.eventos.frame.grid(row=1, column=0, sticky="nsew", padx=(0, 12))

        self._construir_ayuda(body)

        body.grid_columnconfigure(0, weight=1, minsize=760)
        body.grid_columnconfigure(1, weight=0, minsize=self.COLUMNA_DERECHA_ANCHO)
        body.grid_rowconfigure(0, weight=1)
        body.grid_rowconfigure(1, weight=0, minsize=260)

    def _construir_ayuda(self, parent):
        wrap = ctk.CTkFrame(
            parent, fg_color=tema.COLOR_AYUDA_BG,
            corner_radius=14,
            border_color=tema.COLOR_AYUDA_BORDE, border_width=1,
        )
        wrap.grid(row=1, column=1, sticky="nsew")

        cont = ctk.CTkFrame(wrap, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=16, pady=16)

        cab = ctk.CTkFrame(cont, fg_color="transparent")
        cab.pack(fill="x")
        circ = ctk.CTkFrame(
            cab, width=32, height=32, corner_radius=16,
            fg_color=tema.COLOR_AYUDA_ICONO_BG,
        )
        circ.pack(side="left")
        circ.pack_propagate(False)
        ctk.CTkLabel(
            circ, text="ⓘ", text_color=tema.COLOR_AYUDA_ICONO_FG,
            font=(tema.FAMILIA_BASE, 15, "bold"),
            fg_color="transparent",
        ).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(
            cab, text="¿Cómo funciona?",
            text_color=tema.COLOR_AYUDA_TITULO,
            font=tema.FUENTE_AYUDA_TITULO,
            fg_color="transparent",
        ).pack(side="left", padx=(10, 0))

        ctk.CTkLabel(
            cont, text="Ejecuta el cliente para comenzar a recibir placas.",
            text_color=tema.COLOR_AYUDA_TXT,
            font=tema.FUENTE_AYUDA_BODY,
            wraplength=340, justify="left",
            fg_color="transparent",
        ).pack(anchor="w", pady=(10, 6))

        comando = (f".\\build\\src\\cliente\\cliente_generador.exe "
                   f"--puerto {self.puerto} --modo demo "
                   f"--intervalo 2 --max-eventos 10")
        bloque = ctk.CTkFrame(cont, fg_color=tema.COLOR_AYUDA_CMD_BG,
                               corner_radius=8)
        bloque.pack(fill="x", pady=(2, 6))
        ctk.CTkLabel(
            bloque, text=comando,
            text_color=tema.COLOR_AYUDA_CMD_FG,
            font=tema.FUENTE_AYUDA_CMD,
            wraplength=320, justify="left",
            fg_color="transparent",
        ).pack(fill="x", padx=10, pady=8)

        ctk.CTkLabel(
            cont,
            text=("Para probar entre dos PCs, agrega "
                  "--ip <IP_DEL_SERVIDOR> al comando del cliente."),
            text_color=tema.COLOR_AYUDA_TXT,
            font=tema.FUENTE_AYUDA_BODY,
            wraplength=340, justify="left",
            fg_color="transparent",
        ).pack(anchor="w", pady=(4, 0))

    # =============== Servidor / refresco ===============
    def _iniciar_servidor(self):
        try:
            self.servidor.iniciar()
        except RuntimeError as e:
            messagebox.showerror(
                "Error al iniciar el servidor",
                f"No se pudo abrir el puerto {self.puerto}:\n{e}",
                parent=self.root,
            )

    def _programar_refresco(self):
        if self._cerrando:
            return
        self._refresco_id = self.root.after(
            self.INTERVALO_REFRESCO_MS, self._refrescar
        )

    def _refrescar(self):
        if self._cerrando:
            return
        try:
            activo = self.servidor.estaActivo()
            celdas = self.gestor.obtenerCeldas()
            historial = self.gestor.obtenerHistorial()
            total = len(historial)

            self.mapa.refrescar(celdas)
            self.metricas.refrescar(self.gestor, historial, self.pc)

            if total > self.ultimo_total_eventos:
                self.eventos.agregar_nuevos(
                    historial, self.ultimo_total_eventos, self.pc
                )
                self.ultimo_total_eventos = total
                self.ultima_actualizacion = datetime.now()

            if activo:
                color = tema.COLOR_PUNTO_VERDE
                texto = "Servidor activo"
            else:
                color = tema.COLOR_PUNTO_ROJO
                texto = "Servidor detenido"
            if self.chip_estado_pt is not None:
                self.chip_estado_pt.configure(text_color=color)
            self.chip_estado_lbl.configure(text=texto, text_color=color)
            self.punto_footer.configure(text_color=color)
        except Exception as e:
            self.chip_estado_lbl.configure(
                text=f"Error: {e}", text_color=tema.COLOR_PUNTO_ROJO,
            )
        finally:
            self._programar_refresco()

    # =============== CSV ===============
    def _exportar_csv(self):
        try:
            historial = self.gestor.obtenerHistorial()
            total = len(historial)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer el historial:\n{e}",
                                  parent=self.root)
            return

        if total == 0:
            messagebox.showinfo(
                "Sin eventos",
                "El historial está vacío.\n\nEjecuta cliente_generador.exe "
                "para empezar a recibir placas y reintenta.",
                parent=self.root,
            )
            return

        ruta = filedialog.asksaveasfilename(
            parent=self.root, title="Exportar historial",
            defaultextension=".csv",
            initialfile="historial_eventos.csv",
            filetypes=[("CSV (Excel)", "*.csv"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return

        exito, mensaje = exportar_historial_csv(ruta, historial, self.pc)
        if exito:
            messagebox.showinfo("Exportación completa", mensaje, parent=self.root)
        else:
            messagebox.showerror("Error", mensaje, parent=self.root)

    # =============== Cierre ===============
    def cerrar(self, mostrar_resumen=False):
        if self._cerrando:
            return
        self._cerrando = True
        if self._refresco_id is not None:
            try:
                self.root.after_cancel(self._refresco_id)
            except tk.TclError:
                pass

        entradas = salidas = rechazos = 0
        total = 0
        ocupacion = 0
        try:
            historial = self.gestor.obtenerHistorial()
            total = len(historial)
            for i in range(total):
                t = historial[i].getTipo()
                if t == self.pc.TipoEvento_Entrada:
                    entradas += 1
                elif t == self.pc.TipoEvento_Salida:
                    salidas += 1
                elif t == self.pc.TipoEvento_Rechazado:
                    rechazos += 1
            ocupacion = self.gestor.ocupacionActual()
            print("[visualizador] cierre limpio - resumen de la sesion:")
            print(f"  total eventos: {total}")
            print(f"  entradas:      {entradas}")
            print(f"  salidas:       {salidas}")
            print(f"  rechazos:      {rechazos}")
            print(f"  ocupacion final: {ocupacion}/{self.capacidad}")
            sys.stdout.flush()
        except Exception:
            pass

        if mostrar_resumen and total > 0:
            try:
                messagebox.showinfo(
                    "Sesión finalizada",
                    "Resumen de la sesión:\n\n"
                    f"Total de eventos: {total}\n"
                    f"  Entradas: {entradas}\n"
                    f"  Salidas:  {salidas}\n"
                    f"  Rechazos: {rechazos}\n"
                    f"\nOcupación final: {ocupacion}/{self.capacidad}",
                    parent=self.root,
                )
            except tk.TclError:
                pass

        try:
            self.servidor.detener()
        except Exception:
            pass
        try:
            self.root.destroy()
        except tk.TclError:
            pass
