"""
Utilidades transversales: localizacion del binding SWIG y helpers de tiempo.
"""

import os
import sys


def localizar_parqueadero_core():
    """
    Encuentra la carpeta `build/python` que contiene parqueadero_core.py y
    la agrega al sys.path. Retorna la ruta absoluta, o None si no se halla.

    Busca en orden:
      1. <repo>/build/python  (relativo a este archivo)
      2. <cwd>/build/python
    """
    aqui = os.path.dirname(os.path.abspath(__file__))
    candidatos = [
        os.path.join(aqui, "..", "..", "build", "python"),
        os.path.join(os.getcwd(), "build", "python"),
    ]
    for c in candidatos:
        c_norm = os.path.abspath(c)
        if os.path.exists(os.path.join(c_norm, "parqueadero_core.py")):
            if c_norm not in sys.path:
                sys.path.insert(0, c_norm)
            return c_norm
    return None


def texto_tipo_evento(tipo, pc):
    """Devuelve el nombre legible del TipoEvento."""
    if tipo == pc.TipoEvento_Entrada:
        return "Entrada"
    if tipo == pc.TipoEvento_Salida:
        return "Salida"
    if tipo == pc.TipoEvento_Rechazado:
        return "Rechazado"
    return "?"


def exportar_historial_csv(ruta, historial, pc):
    """
    Escribe el historial de eventos a un archivo CSV.
    Formato:
      - codificacion UTF-8 con BOM (compatible con Excel en español).
      - separador ';'
      - encabezados: hora;placa;tipo_evento;celda;observacion

    Retorna (exito: bool, mensaje: str).
    """
    try:
        with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
            f.write("hora;placa;tipo_evento;celda;observacion\n")
            n = len(historial)
            for i in range(n):
                ev = historial[i]
                t = ev.getTipo()
                tipo = texto_tipo_evento(t, pc)
                if t == pc.TipoEvento_Rechazado:
                    celda = ""
                    observacion = "Parqueadero lleno"
                elif t == pc.TipoEvento_Entrada:
                    celda = str(ev.getNumeroCelda())
                    observacion = f"Ocupa celda {ev.getNumeroCelda()}"
                elif t == pc.TipoEvento_Salida:
                    celda = str(ev.getNumeroCelda())
                    observacion = f"Libera celda {ev.getNumeroCelda()}"
                else:
                    celda = ""
                    observacion = ""
                # Si en algun campo apareciera el separador, lo escapamos.
                fila = ";".join(
                    _escapar_csv(c)
                    for c in (ev.getHora(), ev.getPlaca(), tipo, celda, observacion)
                )
                f.write(fila + "\n")
        return True, f"{n} eventos exportados a:\n{ruta}"
    except OSError as e:
        return False, f"No se pudo escribir el archivo:\n{e}"


def _escapar_csv(valor: str) -> str:
    """Escapa un valor para CSV con separador ';'."""
    if ";" in valor or '"' in valor or "\n" in valor:
        return '"' + valor.replace('"', '""') + '"'
    return valor
