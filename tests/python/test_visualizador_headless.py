"""
Validacion alternativa de FASE 6 sin abrir la GUI.

Reproduce el ciclo de vida del visualizador:
  - Carga parqueadero_core desde build/python.
  - Crea GestorParqueadero y ServidorParqueadero.
  - Inicia el servidor embebido en C++.
  - Lanza cliente_generador.exe en otro proceso.
  - Polea obtenerHistorial() cada 300 ms (igual que la GUI).
  - Verifica que el historial crece y contiene los 3 tipos de evento.

Exit code:
  0 si pasa todo
  1 si alguna verificacion falla
  2 si hay error de entorno (binding o cliente_generador no encontrados)
"""

import os
import subprocess
import sys
import time

THIS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(THIS, "..", ".."))
BIND_DIR = os.path.join(ROOT, "build", "python")
CLIENTE_EXE = os.path.join(ROOT, "build", "src", "cliente", "cliente_generador.exe")

PUERTO = 5556        # distinto del default 5555 para no chocar
CAPACIDAD = 3        # para forzar Entradas + Salidas + Rechazos
INTERVALO = 2        # segundos entre envios del cliente
MAX_EVENTOS = 10     # cliente termina tras 10 envios exitosos
TIMEOUT = 30         # techo de espera


def main() -> int:
    if not os.path.exists(os.path.join(BIND_DIR, "parqueadero_core.py")):
        print(f"[FAIL] No se encontro {BIND_DIR}\\parqueadero_core.py", file=sys.stderr)
        return 2
    if not os.path.exists(CLIENTE_EXE):
        print(f"[FAIL] No se encontro {CLIENTE_EXE}", file=sys.stderr)
        return 2

    sys.path.insert(0, BIND_DIR)
    import parqueadero_core as pc

    print(f"== Configuracion ==")
    print(f"  puerto:    {PUERTO}")
    print(f"  capacidad: {CAPACIDAD}")
    print(f"  intervalo: {INTERVALO} s")
    print(f"  max-eventos: {MAX_EVENTOS}")

    print(f"\n== Levantando GestorParqueadero + ServidorParqueadero ==")
    gestor = pc.GestorParqueadero(CAPACIDAD)
    servidor = pc.ServidorParqueadero(PUERTO, gestor)
    servidor.iniciar()
    time.sleep(0.5)

    if not servidor.estaActivo():
        print("[FAIL] el servidor no quedo activo tras iniciar()", file=sys.stderr)
        return 1

    proc = None
    fallos = 0
    try:
        print(f"\n== Lanzando cliente_generador.exe ==")
        proc = subprocess.Popen(
            [
                CLIENTE_EXE,
                "--modo", "demo",
                "--intervalo", str(INTERVALO),
                "--max-eventos", str(MAX_EVENTOS),
                "--puerto", str(PUERTO),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        print(f"\n== Polling obtenerHistorial() cada 300 ms ==")
        ultimo = 0
        muestras = []
        inicio = time.monotonic()
        while time.monotonic() - inicio < TIMEOUT:
            n = len(gestor.obtenerHistorial())
            if n > ultimo:
                muestras.append((time.monotonic() - inicio, n))
                ultimo = n
            if ultimo >= MAX_EVENTOS:
                break
            time.sleep(0.3)

        proc.wait(timeout=5)
        cliente_exit = proc.returncode

        print(f"\n== Muestras (t segundos | historial) ==")
        for t, n in muestras:
            print(f"  t={t:5.2f}s  historial={n}")
        print(f"\nCliente exit code: {cliente_exit}")

        # ---- Aserciones ----
        print(f"\n== Verificaciones ==")
        if cliente_exit != 0:
            print(f"  [FAIL] cliente exit code = {cliente_exit}, esperado 0")
            fallos += 1
        else:
            print(f"  [OK]   cliente exit code = 0")

        if ultimo != MAX_EVENTOS:
            print(f"  [FAIL] historial = {ultimo}, esperado {MAX_EVENTOS}")
            fallos += 1
        else:
            print(f"  [OK]   historial = {MAX_EVENTOS}")

        # Distribucion de tipos: con capacidad=3 y demo de 10 placas,
        # debe haber al menos 1 Entrada, 1 Salida y 1 Rechazado.
        hist = gestor.obtenerHistorial()
        ent = sal = rec = 0
        for i in range(len(hist)):
            t = hist[i].getTipo()
            if t == pc.TipoEvento_Entrada:
                ent += 1
            elif t == pc.TipoEvento_Salida:
                sal += 1
            elif t == pc.TipoEvento_Rechazado:
                rec += 1
        print(f"  distribucion: Entradas={ent}  Salidas={sal}  Rechazos={rec}")

        for nombre, valor in (("Entradas", ent), ("Salidas", sal), ("Rechazos", rec)):
            if valor == 0:
                print(f"  [FAIL] cero {nombre}")
                fallos += 1
            else:
                print(f"  [OK]   hay {nombre}: {valor}")

        # Cadencia: muestreo entre 300ms y 5s tiene que ver crecimiento.
        if len(muestras) < MAX_EVENTOS // 2:
            print(f"  [FAIL] solo {len(muestras)} muestras detectadas; "
                  f"polling no esta viendo crecimientos")
            fallos += 1
        else:
            print(f"  [OK]   polling detecto {len(muestras)} crecimientos del historial")

    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
        servidor.detener()

    if fallos == 0:
        print(f"\n=== OK -- Flujo cliente -> servidor embebido -> historial validado ===")
        return 0
    print(f"\n=== FALLO -- {fallos} verificacion(es) no pasaron ===")
    return 1


if __name__ == "__main__":
    sys.exit(main())
