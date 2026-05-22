"""
Entry point del visualizador del parqueadero.

Carga parqueadero_core desde build/python, construye GestorParqueadero +
ServidorParqueadero, arranca el servidor embebido en C++ via SWIG, y abre
la GUI con polling de 300 ms.

Uso:
    python visualizador/app/main.py [--puerto N] [--capacidad N] [--auto-cerrar SEG]
"""

import argparse
import os
import sys

# Agregar el directorio del paquete a sys.path para que los modulos del
# visualizador puedan importarse entre si sin paquete formal.
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from utilidades import localizar_parqueadero_core


def main():
    parser = argparse.ArgumentParser(
        description="Visualizador del parqueadero (Tkinter + SWIG)"
    )
    parser.add_argument(
        "--puerto", type=int, default=5555,
        help="Puerto TCP donde escucha el servidor embebido (default 5555)",
    )
    parser.add_argument(
        "--capacidad", type=int, default=20,
        help="Capacidad del parqueadero en celdas (default 20)",
    )
    parser.add_argument(
        "--auto-cerrar", type=int, default=0,
        help="Cierra la ventana tras N segundos (para pruebas; 0 = no aplica)",
    )
    args = parser.parse_args()

    ruta = localizar_parqueadero_core()
    if ruta is None:
        print(
            "ERROR: no se encontro parqueadero_core.py en build/python/.\n"
            "Compila la FASE 5 primero:\n"
            '  $env:Path = "C:\\msys64\\ucrt64\\bin;C:\\Program Files\\CMake\\bin;" + $env:Path\n'
            '  cmake -S . -B build -G "MinGW Makefiles" `\n'
            '      -DCMAKE_MAKE_PROGRAM="C:\\ProgramData\\chocolatey\\bin\\make.exe" `\n'
            '      -DCMAKE_CXX_COMPILER="C:\\msys64\\ucrt64\\bin\\g++.exe" `\n'
            '      -DCMAKE_BUILD_TYPE=Release\n'
            '  cmake --build build',
            file=sys.stderr,
        )
        return 1

    try:
        import parqueadero_core as pc
    except ImportError as e:
        print(
            f"ERROR al importar parqueadero_core desde {ruta}:\n  {e}\n"
            "Verifica que build/python contiene _parqueadero_core.pyd "
            "y libwinpthread-1.dll.",
            file=sys.stderr,
        )
        return 1

    import customtkinter as ctk
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    from ventana_principal import VentanaPrincipal

    root = ctk.CTk()
    try:
        app = VentanaPrincipal(
            root, pc, capacidad=args.capacidad, puerto=args.puerto
        )
    except Exception as e:
        print(f"ERROR al construir la ventana: {e}", file=sys.stderr)
        root.destroy()
        return 1

    if args.auto_cerrar > 0:
        root.after(
            args.auto_cerrar * 1000,
            lambda: app.cerrar(mostrar_resumen=False),
        )

    try:
        root.mainloop()
    except KeyboardInterrupt:
        app.cerrar()

    return 0


if __name__ == "__main__":
    sys.exit(main())
