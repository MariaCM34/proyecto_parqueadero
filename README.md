# Proyecto Parqueadero

Sistema cliente/servidor en C++ con visualizador en Python para administrar un parqueadero. Cumple los requisitos de la 3era entrega del curso de Estructura de Datos 2026-1.

## Arquitectura

Dos procesos comunicados por socket TCP:

- **ClienteGenerador** (C++, PC 1) — genera placas con patrón `AAA000` y las envía cada 2 o 5 segundos.
- **VisualizadorParqueadero** (Python, PC 2) — carga la librería dinámica `parqueadero_core` generada con SWIG, que embebe en el mismo proceso `ServidorParqueadero` (C++) y el `NúcleoParqueadero` (C++). La GUI consulta el estado por polling cada 300 ms.

Detalle visual y modelo de clases en [docs/uml/img/](docs/uml/img/).

## Estado del proyecto

| Fase | Estado | Validación |
|------|--------|------------|
| 1 — Estructura base | completada | — |
| 2 — Núcleo C++ | completada | compila sin warnings |
| 3 — Pruebas del núcleo | completada | 41/41 aserciones |
| 4 — Cliente + servidor por socket | completada | 10 eventos demo OK |
| 5 — Librería dinámica con SWIG | completada | 25/25 aserciones Python |
| 6 — Visualizador Python (Tkinter) | completada | GUI end-to-end + headless |
| 7 — Funcionalidad premium + docs | completada | CSV, resumen, manuales |

## Requisitos

- **C++17** — MSYS2 UCRT64 g++ 15.x (probado) o cualquier compilador C++17.
- **CMake** 3.20+ (probado con 4.3.2).
- **SWIG** 4.1+ (probado con 4.4.1).
- **Python** 3.10+ con Tkinter (probado con 3.14.2; Tkinter viene con la distribución estándar).
- **GNU make** 4.4.1+ (instalable vía Chocolatey).

## Comandos rápidos

```powershell
# 1) Configurar PATH temporal con SWIG + CMake
$env:Path = "C:\msys64\ucrt64\bin;C:\Program Files\CMake\bin;" + $env:Path

# 2) Compilar todo
cmake -S . -B build -G "MinGW Makefiles" `
    -DCMAKE_MAKE_PROGRAM="C:\ProgramData\chocolatey\bin\make.exe" `
    -DCMAKE_CXX_COMPILER="C:\msys64\ucrt64\bin\g++.exe" `
    -DCMAKE_BUILD_TYPE=Release
cmake --build build

# 3) Abrir el visualizador (servidor + GUI en el mismo proceso)
python visualizador\app\main.py --puerto 5555 --capacidad 20

# 4) En otra terminal, lanzar el cliente
.\build\src\cliente\cliente_generador.exe --puerto 5555 --modo demo --intervalo 2 --max-eventos 10
```

Para una demostración **con todos los tipos de evento** (Entrada, Salida y Rechazado), abrir el visualizador con `--capacidad 3` en lugar de 20.

## Pruebas

```powershell
# Núcleo C++ (FASE 3)
.\build\test_nucleo.exe                                       # 41/41

# Binding SWIG (FASE 5)
$env:PYTHONPATH = "$PWD\build\python"
python tests\python\test_import_parqueadero.py                 # 25/25

# Visualizador end-to-end sin GUI (FASE 6)
python tests\python\test_visualizador_headless.py              # historial = 10, 3 tipos
```

Detalle completo en [docs/pruebas.md](docs/pruebas.md).

## Estructura del proyecto

```
.
├── src/
│   ├── nucleo/        ← lógica de dominio (Gestor, Celda, Evento, Registro, GeneradorPlacas)
│   ├── red/           ← protocolo TCP + ServidorParqueadero
│   ├── cliente/       ← ClienteGenerador.exe
│   ├── servidor/      ← servidor_parqueadero_demo.exe (standalone, sin GUI)
│   └── swig/          ← parqueadero.i (interfaz SWIG)
├── visualizador/
│   └── app/           ← VisualizadorParqueadero.py + paneles Tkinter
├── tests/
│   ├── nucleo/        ← test_nucleo.cpp (41 aserciones)
│   └── python/        ← test_import_parqueadero.py, test_visualizador_headless.py
├── config/            ← archivos .ini de referencia + demo-secuencia.txt
├── docs/              ← arquitectura, visión, decisiones, UML, manuales
└── CMakeLists.txt
```

## Documentación

### Diseño
- [docs/arquitectura.md](docs/arquitectura.md) — visión arquitectónica.
- [docs/vision-premium.md](docs/vision-premium.md) — alcance de nivel superior + criterios de aceptación.
- [docs/decisiones-tecnicas.md](docs/decisiones-tecnicas.md) — 15 decisiones técnicas cerradas.
- [docs/uml/](docs/uml/) — diagramas: UML general, modelo de clases, componentes, secuencia, despliegue.

### Operación
- [docs/manual-ejecucion.md](docs/manual-ejecucion.md) — instalación, build, ejecución en 1 PC y en 2 PCs, firewall.
- [docs/manual-sustentacion.md](docs/manual-sustentacion.md) — guion de sustentación paso a paso.
- [docs/pruebas.md](docs/pruebas.md) — qué se prueba, cómo y resultados esperados.

## Autores y curso

ITM — Estructura de Datos 2026-1, 3era entrega.

> El sistema interno `.ai/` es soporte local de desarrollo: **no forma parte del entregable académico** y está excluido del repositorio por `.gitignore`.
