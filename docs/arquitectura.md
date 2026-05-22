# Arquitectura del Sistema de Parqueadero

> Este documento es el **contrato** entre diseño y código. Si durante la implementación el diseño cambia, **primero se actualizan los diagramas UML y este archivo**, luego el código.

---

## Resumen ejecutivo

Sistema cliente-servidor en C++ con visualizador en Python. Un proceso en C++ (`ClienteGenerador`) genera placas aleatorias cada 2 o 5 segundos y las envía por socket TCP a un proceso en Python (`VisualizadorParqueadero`). El visualizador carga una librería dinámica generada con SWIG que contiene el núcleo C++ del parqueadero (gestión de celdas, eventos, historial) y el servidor de sockets en C++. Cuando llega una placa: si no está asignada a ninguna celda se asigna a una celda libre (evento Entrada); si ya está asignada se libera la celda (evento Salida). El visualizador refresca la interfaz gráfica consultando el estado del núcleo a través de la librería SWIG.

---

## Convenciones obligatorias del proyecto

- **Idioma:** todos los nombres de carpetas, archivos, clases, métodos, variables principales, documentación, diagramas UML y mensajes de commit están en **español**. Sin tildes ni eñes en identificadores de código; con tildes en documentación y comentarios.
- **Excepciones permitidas:** términos técnicos estándar (`socket`, `SWIG`, `CMake`, `Python`, `README`, `main`, `TCP`) y nombres impuestos por herramientas.
- **Sistema `.ai/`:** es soporte local de desarrollo, **no forma parte del entregable académico**. Debe excluirse del repositorio remoto y de los commits (vía `.gitignore`).

---

## Cumplimiento de la rúbrica

| Criterio                                  | Peso | Cómo lo cubre la arquitectura                                                                 |
|-------------------------------------------|------|-----------------------------------------------------------------------------------------------|
| Funcionalidad                             | 15%  | Generación de placas, envío, recepción, gestión de celdas, detección de placa repetida, historial. |
| Comunicación entre PCs                    | 25%  | Sockets TCP en C++ entre `ClienteGenerador` (PC1) y `ServidorParqueadero` (PC2).             |
| Librerías dinámicas mediante SWIG         | 25%  | `parqueadero_core.pyd`/`.so` wrappea el núcleo C++ y el servidor de sockets; importada por Python. |
| Interfaz gráfica                          | 15%  | `VisualizadorParqueadero.py` con Tkinter consume estado vía la librería SWIG.                |
| Git, ramas, documentación y UML           | 20%  | Workflow definido (privado en `.ai/`), `docs/uml/` con PlantUML como contrato del diseño.    |

---

## Procesos del sistema

| Proceso                       | Lenguaje | Rol                                                                                                | PC objetivo |
|-------------------------------|----------|----------------------------------------------------------------------------------------------------|-------------|
| `ClienteGenerador.exe`        | C++      | Genera placas y las envía por TCP cada 2 o 5 segundos.                                              | PC 1        |
| `VisualizadorParqueadero.py`  | Python   | Carga `parqueadero_core` (SWIG), arranca el servidor TCP en C++ y renderiza la GUI.                 | PC 2        |

> Son **dos procesos diferentes** comunicados por sockets TCP. El componente `ServidorParqueadero` (C++) **no es un ejecutable independiente**: vive dentro del proceso del visualizador a través de la librería dinámica generada por SWIG. Esto cumple literalmente "el envío y recepción se hacen en C++" y "el visualizador usa una librería dinámica creada mediante SWIG".

---

## Componentes

### 1. `ClienteGenerador` (C++, PC1)
Ejecutable que orquesta la generación y el envío.
- Usa `GeneradorPlacas` para producir cadenas tipo `ABC123`.
- Abre un socket TCP cliente hacia la IP/puerto del servidor.
- Cada 2 o 5 segundos (configurable) envía un mensaje `placa|hora` o `{placa, hora}`.

### 2. `GeneradorPlacas` (C++, parte de la librería del núcleo)
Componente reusable que produce placas aleatorias siguiendo un patrón configurable (por defecto: 3 letras + 3 dígitos). Reside en el cliente, pero es parte de `libnucleo` para que también se pueda invocar desde el servidor en modo demo.

### 3. `ServidorParqueadero` (C++, dentro de la librería dinámica)
Clase que abre un socket TCP servidor, acepta conexiones, lee mensajes en un hilo dedicado y llama a `GestorParqueadero::procesarPlaca` por cada placa recibida.
- Expone `iniciar(puerto)` y `detener()` a Python vía SWIG.
- Compartirá el mismo `GestorParqueadero` que consulta el visualizador.

### 4. `NucleoParqueadero` (C++, librería)
Conjunto de clases que modelan el dominio:
- `GestorParqueadero` — orquestador de celdas e historial.
- `CeldaParqueadero` — celda individual con número, estado y placa actual.
- `EventoParqueadero` — registro de una entrada o salida (placa, hora, celda, tipo).
- `TipoEvento` — enum `Entrada` / `Salida`.
- `RegistroEventos` — historial cronológico de eventos.

### 5. `PuenteParqueadero` (SWIG, archivo `.i`)
Archivo de interfaz SWIG que declara qué clases y métodos de `NucleoParqueadero` + `ServidorParqueadero` se exponen a Python. Genera, vía SWIG, el código `*_wrap.cxx` que se compila junto a las librerías C++ en el módulo Python.

### 6. Librería dinámica `parqueadero_core` (`.pyd` en Windows / `.so` en Linux)
Artefacto compilado producto de combinar:
- `libnucleo` (C++).
- Componente `ServidorParqueadero` (C++).
- Código generado por SWIG a partir de `PuenteParqueadero.i`.

Es lo que Python importa con `import parqueadero_core`.

### 7. `VisualizadorParqueadero` (Python, PC2)
Aplicación con interfaz gráfica (Tkinter):
- Importa `parqueadero_core`.
- Crea `GestorParqueadero(capacidad)` y `ServidorParqueadero(puerto, gestor)`.
- Lanza el servidor (`servidor.iniciar()`).
- En un timer de Tkinter, consulta `gestor.obtenerCeldas()` y `gestor.obtenerHistorial()` para refrescar widgets.

---

## Cadena de dependencias clave

```
NucleoParqueadero (C++)
        ↓ (incluido en)
PuenteParqueadero (SWIG, .i)
        ↓ (genera + compila)
Librería dinámica parqueadero_core (.pyd / .so)
        ↓ (import)
VisualizadorParqueadero (Python)
```

---

## Flujo de datos: ciclo de vida de una placa

1. `ClienteGenerador` genera `ABC123` con `GeneradorPlacas`.
2. `ClienteGenerador` envía `ABC123` + hora local al socket del servidor.
3. `ServidorParqueadero` (dentro del proceso Python) lee el mensaje, lo deserializa, llama `gestor.procesarPlaca("ABC123", hora)`.
4. `GestorParqueadero` busca si `ABC123` ya está en alguna celda:
   - **No está** → busca una celda libre, la marca como ocupada por `ABC123`, registra evento de tipo `Entrada`.
   - **Sí está** → libera la celda, registra evento de tipo `Salida`.
5. El gestor devuelve el `EventoParqueadero` resultante; el servidor lo descarta (no se responde nada o se responde un `ACK` mínimo).
6. El timer de la GUI (cada 250-500 ms) consulta `gestor.obtenerCeldas()` y `gestor.obtenerHistorial()` y refresca la pantalla.

---

## Decisiones técnicas

| ID         | Decisión                                                                                          |
|------------|---------------------------------------------------------------------------------------------------|
| ARQ-01     | Dos procesos: cliente C++ y visualizador Python. `ServidorParqueadero` se integra al visualizador como componente C++ cargado por SWIG, no como `.exe` separado. |
| ARQ-02     | Comunicación TCP con framing por prefijo de longitud (4 bytes big-endian) + payload texto.        |
| ARQ-03     | Núcleo C++ es **single-threaded lógicamente**; la concurrencia entre el hilo del servidor y el polling del GUI se resuelve con un mutex dentro de `GestorParqueadero`. |
| ARQ-04     | Visualizador usa polling con timer de Tkinter (cada 250-500 ms) en lugar de callback desde C++ para evitar cruces de hilos hacia el main loop del GUI. |
| ARQ-05     | Capacidad del parqueadero configurable al iniciar (parámetro en línea de comandos o archivo).     |
| ARQ-06     | Placa repetida implica **salida**, sin importar cuánto tiempo lleva estacionado el vehículo.       |
| ARQ-07     | Parqueadero lleno + placa nueva: el gestor lanza excepción; el servidor la atrapa, la registra en `RegistroEventos` como evento descartado y sigue. |

---

## Decisiones pendientes (a confirmar antes de implementar)

1. **Formato de mensaje:** ¿texto plano `placa|hora\n`, JSON, o binario?
2. **Capacidad por defecto:** ¿20 celdas? ¿50? La rúbrica no lo especifica.
3. **Patrón de placa:** ¿`AAA000` (3 letras + 3 dígitos colombiano estándar) u otro?
4. **Hora:** ¿la asigna el cliente al generar, o el servidor al recibir? (Recomendado: el cliente la genera, el servidor confía).
5. **Toolkit de GUI:** Tkinter (recomendado, sin dependencias) o PyQt/customtkinter.
6. **Persistencia:** ¿el historial se guarda en archivo al cerrar? La rúbrica no lo exige; lo dejamos opcional.
7. **Reintentos del cliente:** ¿reintenta si el servidor está caído, o aborta?

Estas se resuelven con un mini-RFC corto al iniciar la fase de implementación o se asumen con valor por defecto documentado en `.ai/decision-log.md`.

---

## Reglas de evolución del UML

- Si una clase aparece en los `.puml` de `docs/uml/`, **debe existir en el código** con ese nombre.
- Si una clase NO aparece en los `.puml`, **no se crea hasta actualizar el UML**.
- Cambios de diseño durante la fase de código: editar `.puml` y este archivo **primero**, hacer commit del cambio de diseño, luego implementar.
- Los `.puml` se renderizan con PlantUML; el repositorio guarda la fuente, no las imágenes (para facilitar diff).

---

## Mapa de archivos UML

| Archivo                                           | Vista                                                  |
|---------------------------------------------------|--------------------------------------------------------|
| [uml/01-componentes.puml](uml/01-componentes.puml)               | Componentes y su distribución entre procesos.          |
| [uml/02-clases-nucleo.puml](uml/02-clases-nucleo.puml)           | Clases del núcleo C++ con atributos y métodos.         |
| [uml/03-secuencia-entrada-salida.puml](uml/03-secuencia-entrada-salida.puml) | Flujo dinámico de una entrada y una salida.            |
| [uml/04-despliegue-dos-pcs.puml](uml/04-despliegue-dos-pcs.puml) | Despliegue físico en dos máquinas.                     |
