"""
Smoke test del binding SWIG.
Valida la importacion y el comportamiento basico del nucleo expuesto a Python.

Exit code:
  0 si todas las aserciones pasan
  1 si alguna aserciion falla
  2 si la importacion misma falla
"""

import os
import sys


def main() -> int:
    total = 0
    fallos = 0

    def check(caso: str, condicion: bool, detalle: str = "") -> None:
        nonlocal total, fallos
        total += 1
        if condicion:
            print(f"  [OK]   {caso}")
        else:
            fallos += 1
            extra = f" -- {detalle}" if detalle else ""
            print(f"  [FAIL] {caso}{extra}")

    print("Python:", sys.version.split()[0])
    print("PYTHONPATH:", os.environ.get("PYTHONPATH", "(no establecido)"))
    print()

    # ------------------------------------------------------------
    print("== Caso 1: importacion del modulo ==")
    try:
        import parqueadero_core as pc
    except ImportError as e:
        print(f"  [FAIL] import parqueadero_core: {e}")
        return 2
    print("  [OK]   import parqueadero_core")
    print(f"  modulo cargado desde: {pc.__file__}")

    # ------------------------------------------------------------
    print("\n== Caso 2: GestorParqueadero(20) ==")
    gestor = pc.GestorParqueadero(20)
    check("instancia creada", gestor is not None)
    check("capacidadTotal() == 20", gestor.capacidadTotal() == 20)
    check("ocupacionActual() == 0 al inicio", gestor.ocupacionActual() == 0)

    # ------------------------------------------------------------
    print("\n== Caso 3: procesarPlaca ABC123 -> Entrada ==")
    evento1 = gestor.procesarPlaca("ABC123", "2026-05-17 20:00:00")
    check("tipo == TipoEvento_Entrada",
          evento1.getTipo() == pc.TipoEvento_Entrada,
          detalle=f"obtenido={evento1.getTipo()}")
    check("placa == ABC123", evento1.getPlaca() == "ABC123")
    check("numero de celda == 1", evento1.getNumeroCelda() == 1)
    check("ocupacion ahora = 1", gestor.ocupacionActual() == 1)
    check("buscarCeldaPorPlaca(ABC123) == 1",
          gestor.buscarCeldaPorPlaca("ABC123") == 1)

    # ------------------------------------------------------------
    print("\n== Caso 4: procesarPlaca ABC123 repetida -> Salida ==")
    evento2 = gestor.procesarPlaca("ABC123", "2026-05-17 20:05:00")
    check("tipo == TipoEvento_Salida",
          evento2.getTipo() == pc.TipoEvento_Salida,
          detalle=f"obtenido={evento2.getTipo()}")
    check("placa == ABC123", evento2.getPlaca() == "ABC123")
    check("numero de celda == 1", evento2.getNumeroCelda() == 1)
    check("ocupacion vuelve a 0", gestor.ocupacionActual() == 0)
    check("buscarCeldaPorPlaca(ABC123) == -1",
          gestor.buscarCeldaPorPlaca("ABC123") == -1)

    # ------------------------------------------------------------
    print("\n== Caso 5: obtenerHistorial tiene 2 eventos ==")
    historial = gestor.obtenerHistorial()
    check("historial es iterable", historial is not None)
    check("historial.size() == 2", len(historial) == 2,
          detalle=f"obtenido={len(historial)}")
    if len(historial) >= 2:
        check("evt[0] Entrada ABC123",
              historial[0].getPlaca() == "ABC123"
              and historial[0].getTipo() == pc.TipoEvento_Entrada)
        check("evt[1] Salida ABC123",
              historial[1].getPlaca() == "ABC123"
              and historial[1].getTipo() == pc.TipoEvento_Salida)

    # ------------------------------------------------------------
    print("\n== Caso 6: GeneradorPlacas y TipoEvento expuestos ==")
    import re
    gen = pc.GeneradorPlacas(42)
    placa_gen = gen.generarPlaca()
    check("GeneradorPlacas.generarPlaca() formato AAA000",
          bool(re.match(r"^[A-Z]{3}[0-9]{3}$", placa_gen)),
          detalle=f"placa generada: {placa_gen}")

    check("TipoEvento_Rechazado existe",
          hasattr(pc, "TipoEvento_Rechazado"))

    # ------------------------------------------------------------
    print("\n== Caso 7: obtenerCeldas devuelve VectorCeldas ==")
    g2 = pc.GestorParqueadero(5)
    g2.procesarPlaca("AAA000", "2026-05-17 21:00:00")
    g2.procesarPlaca("BBB111", "2026-05-17 21:01:00")
    celdas = g2.obtenerCeldas()
    check("celdas tiene 5 elementos", len(celdas) == 5)
    if len(celdas) == 5:
        check("celda 1 ocupada por AAA000",
              celdas[0].estaOcupada() and celdas[0].getPlaca() == "AAA000")
        check("celda 5 libre", not celdas[4].estaOcupada())

    # ------------------------------------------------------------
    print("\n== Caso 8: ServidorParqueadero accesible (sin iniciar socket) ==")
    g3 = pc.GestorParqueadero(3)
    srv = pc.ServidorParqueadero(0, g3)  # puerto 0 = solo verifica binding
    check("ServidorParqueadero construido", srv is not None)
    check("puerto() retorna 0", srv.puerto() == 0)
    check("estaActivo() == False antes de iniciar", srv.estaActivo() is False)

    # ------------------------------------------------------------
    aprobadas = total - fallos
    print(f"\n=== Resultado: {aprobadas} / {total} aserciones aprobadas ===")
    if fallos == 0:
        print("OK -- Binding SWIG validado.")
        return 0
    print(f"FALLO -- {fallos} asercion(es) no pasaron.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
