# Manual de Sustentación

> Guion paso a paso para la sustentación del proyecto. Pensado para que cualquier integrante del equipo pueda presentar con seguridad. Cada paso lleva qué mostrar, qué decir y qué pregunta del evaluador anticipar.

---

## Preparación previa (5 min antes de la sustentación)

1. Abrir una terminal en la raíz del repositorio.
2. Configurar el `PATH`:
   ```powershell
   $env:Path = "C:\msys64\ucrt64\bin;C:\Program Files\CMake\bin;" + $env:Path
   ```
3. Verificar que `build/` ya tiene el proyecto compilado. Si no:
   ```powershell
   cmake --build build
   ```
4. Tener abiertos en VS Code:
   - `docs/uml/img/uml-general.png`
   - `docs/uml/img/modelo-sistema.png`
   - `src/nucleo/gestor_parqueadero.cpp`
   - `src/swig/parqueadero.i`
   - `visualizador/app/main.py`

---

## Paso 1 — UML General

**Qué mostrar:** [docs/uml/img/uml-general.png](uml/img/uml-general.png).

**Qué decir:**
> "Esta es la vista por capas del sistema. PC 1 corre el cliente generador de placas en C++. Le envía cada 2 o 5 segundos un mensaje `placa|hora` por socket TCP. En PC 2 corre el visualizador Python, que carga una librería dinámica generada con SWIG. Esa librería incluye el servidor que recibe el socket y el núcleo del parqueadero, ambos en C++."

**Pregunta anticipada:** *"¿Por qué el servidor está adentro del proceso Python?"*
> "Porque la rúbrica pide que Python use una librería dinámica con SWIG y que la recepción del socket esté en C++. La forma más natural de cumplir las dos cosas es exponer el servidor C++ vía SWIG: Python lo invoca, pero el socket es código C++ corriendo en un hilo nativo."

---

## Paso 2 — UML de clases

**Qué mostrar:** [docs/uml/img/modelo-sistema.png](uml/img/modelo-sistema.png).

**Qué decir:**
> "El núcleo del dominio tiene `GestorParqueadero` como orquestador, que **contiene** un vector de `CeldaParqueadero` y un `RegistroEventos`. El registro **almacena** los `EventoParqueadero`, cada uno con su `TipoEvento` (Entrada, Salida o Rechazado). `GeneradorPlacas` genera placas con patrón `AAA000`. `ServidorParqueadero` recibe del socket y delega en el gestor. `PuenteParqueadero` es el archivo de interfaz SWIG: no es una clase de dominio, es lo que permite que Python importe la librería dinámica."

**Pregunta anticipada:** *"¿Por qué `ServidorParqueadero` no aparece como proceso independiente?"*
> "Porque conceptualmente es un componente C++, no un .exe separado. Vive embebido en el proceso Python a través de la librería dinámica SWIG. Eso está aclarado en la nota anexa al diagrama de clases."

---

## Paso 3 — Núcleo C++

**Qué mostrar:** abrir `src/nucleo/gestor_parqueadero.cpp`, ir a `procesarPlaca`.

**Qué decir:**
> "Esta función implementa las tres reglas de negocio:
> 1. Si la placa ya está en una celda → libera la celda y registra `Salida`.
> 2. Si la placa no está y hay celda libre → ocupa la primera libre y registra `Entrada`.
> 3. Si la placa no está y todas las celdas están llenas → registra `Rechazado` sin tocar celdas.
>
> El método está protegido con `std::mutex` porque dos hilos lo tocan: el hilo del servidor (al recibir un mensaje) y el polling del visualizador (al consultar el estado)."

---

## Paso 4 — Prueba del núcleo

**Qué mostrar:** correr en terminal:
```powershell
.\build\test_nucleo.exe
```

**Qué decir:**
> "Esta suite ejercita los cinco casos clave: entrada con placa nueva, salida con placa repetida, rechazo por parqueadero lleno, historial actualizado y el generador de placas que produce el patrón correcto. 41 aserciones, todas en verde."

**Pregunta anticipada:** *"¿Por qué no usan un framework de pruebas?"*
> "Para no agregar dependencias externas a una entrega académica. El framework propio es mínimo: contador de aserciones, mensajes claros, exit code coherente. Sirve perfecto y el evaluador no tiene que instalar nada extra para reproducirlo."

---

## Paso 5 — Socket cliente-servidor

**Qué mostrar:** abrir dos terminales.

**Terminal A** (servidor standalone, sin GUI todavía):
```powershell
.\build\src\servidor\servidor_parqueadero_demo.exe --puerto 5555 --capacidad 3 --auto-detener 25
```

**Terminal B** (cliente):
```powershell
.\build\src\cliente\cliente_generador.exe --puerto 5555 --modo demo --intervalo 2 --max-eventos 10
```

**Qué decir:**
> "El cliente C++ se conecta por socket TCP y envía placa-hora con framing de 4 bytes big-endian que indica la longitud del payload. El servidor recibe en C++, parsea, valida con regex, y llama al núcleo. Si llega un mensaje malformado, lo descarta con un warning y sigue. Si el servidor estuviera caído, el cliente reintenta cada 3 segundos hasta que aparezca."

**Pregunta anticipada:** *"¿Por qué hay un cliente C++? ¿No podría ser Python?"*
> "Porque la rúbrica exige que **el envío y la recepción** estén en C++. El cliente cumple la mitad de esa exigencia. El visualizador cumple la otra mitad sin contradicción, porque el servidor TCP que recibe vive en C++ dentro de la librería SWIG."

---

## Paso 6 — SWIG importado desde Python

**Qué mostrar:** terminal:
```powershell
$env:PYTHONPATH = "$PWD\build\python"
python tests\python\test_import_parqueadero.py
```

**Qué decir:**
> "SWIG generó `parqueadero_core.pyd` a partir de `src/swig/parqueadero.i`. Python lo importa con una sola línea. Estas 25 aserciones verifican que las clases del núcleo C++ funcionan desde Python: crear un gestor, procesar placas, leer el historial, iterar el vector de celdas, y construir el `ServidorParqueadero` apuntando a un puerto."

**Pregunta anticipada:** *"¿Cómo usa Python la librería dinámica?"*
> "Importa `parqueadero_core`, que es un módulo Python autogenerado. Detrás de cada llamada hay código C++. Por ejemplo, `gestor.procesarPlaca('ABC123', '10:00:00')` llama directamente al método C++ del `GestorParqueadero` real en memoria. No hay socket entre Python y C++ — es una llamada de función directa, mediada por SWIG."

---

## Paso 7 — Visualizador funcionando

**Qué mostrar:** lanzar la GUI:
```powershell
python visualizador\app\main.py --puerto 5555 --capacidad 3
```

**Qué decir:**
> "El visualizador es el proceso servidor: importa `parqueadero_core`, crea el gestor con capacidad 3 (para ver rechazos), construye el `ServidorParqueadero` que abre el puerto 5555, y lo arranca. El servidor corre en un hilo C++ recibiendo mensajes. La GUI consulta el estado por polling cada 300 milisegundos — no hay callbacks de C++ a Tkinter porque Tkinter no es thread-safe.
>
> En la parte superior se ve el estado del servidor en verde. A la izquierda, el mapa de 3 celdas. A la derecha, las métricas. Abajo, el historial vacío con la sugerencia de ejecutar el cliente."

---

## Paso 8 — Modo demo

**Qué mostrar:** en otra terminal, lanzar el cliente en modo demo:
```powershell
.\build\src\cliente\cliente_generador.exe --puerto 5555 --modo demo --intervalo 2 --max-eventos 10
```

**Qué decir mientras los eventos llegan:**
> "Aquí van las 10 placas guionadas. Las primeras tres entran y ocupan las celdas 1, 2 y 3. La cuarta es `JKL012` y como no hay celdas libres se registra como **Rechazado** — la fila aparece roja en el historial y la métrica de rechazos sube. Después llega `ABC123` otra vez: el sistema reconoce la placa repetida y **libera la celda 1** — fila naranja, salida registrada. La celda 1 vuelve a verde en el mapa."

**Pregunta anticipada:** *"¿Cómo sabe que es la misma placa?"*
> "El `GestorParqueadero` recorre las celdas buscando una con la misma placa. Si la encuentra, ese es el ciclo de salida. Está implementado en `procesarPlaca` con un mutex que sincroniza la lectura. Es O(n) sobre la capacidad — para 20 celdas es trivialmente rápido. Si la capacidad fuera muy grande, valdría la pena un `unordered_map<placa, indiceCelda>` adicional; lo dejamos como mejora futura."

---

## Paso 9 — Exportación CSV

**Qué mostrar:** en la GUI, click en **Exportar CSV** (esquina superior derecha del panel inferior de eventos). Guardar como `historial_eventos.csv`. Abrir el archivo en Excel o el bloc de notas.

**Qué decir:**
> "El historial vive en memoria pero se exporta a CSV cuando se necesita. El formato usa punto-y-coma como separador (compatible con Excel en español) y UTF-8 con BOM para que las tildes se vean correctamente. Las columnas son hora, placa, tipo, celda y observación."

**Pregunta anticipada:** *"¿Por qué no guardan automáticamente?"*
> "Porque la rúbrica no exige persistencia. Una base de datos sería sobreingeniería para este alcance. El export bajo demanda da al evaluador exactamente lo que pediría en un caso real: una evidencia traceable de la sesión."

---

## Paso 10 — Relación con la rúbrica

**Qué mostrar:** abrir `docs/vision-premium.md` sección 7 (tabla rúbrica vs mejoras).

**Qué decir:**
> "Cada decisión del proyecto está mapeada a la rúbrica:
> - **Funcionalidad (15 %)** — núcleo cumple las tres reglas (Entrada/Salida/Rechazado), probado con 41 aserciones.
> - **Comunicación entre PCs (25 %)** — sockets TCP en C++ entre cliente y servidor, configurables por IP y puerto, demostrable corriendo el cliente desde otro PC con `--ip <ip>`.
> - **Librerías dinámicas con SWIG (25 %)** — `parqueadero_core.pyd` generada con SWIG, expone GestorParqueadero, ServidorParqueadero y todo el núcleo a Python; probado con 25 aserciones.
> - **Interfaz gráfica (15 %)** — Tkinter sin dependencias externas, mapa visual, métricas en vivo, historial coloreado, exportación CSV.
> - **Git, documentación y UML (20 %)** — UML como contrato (5 vistas en `docs/uml/`), tres documentos de visión-arquitectura-decisiones, manuales de ejecución y sustentación, README riguroso."

---

## Demostración de comunicación entre PCs (si hay tiempo y red)

> "Si tuviéramos una segunda máquina ahora, sólo necesitaríamos copiar `cliente_generador.exe` a la otra PC, abrir el puerto 5555 en el firewall, y ejecutar:
> ```powershell
> .\cliente_generador.exe --ip <IP_de_esta_PC> --puerto 5555 --modo demo
> ```
> y los eventos llegarían a este mismo visualizador desde la red."

---

## Cierre

**Qué decir:**
> "Para cerrar: el sistema fue diseñado primero (5 diagramas UML), las decisiones técnicas se cerraron antes de codear (15 entradas en `decisiones-tecnicas.md`), y la implementación siguió un orden estricto: núcleo → tests → sockets → SWIG → GUI → premium. El UML es contrato: cada clase del modelo existe en el código con la firma documentada. Esto no es solo un trabajo entregado, es un proyecto defendible."

---

## Frases clave para llevar memorizadas

| Pregunta | Respuesta de bolsillo |
|---|---|
| ¿Por qué C++ para el cliente? | "La rúbrica pide envío en C++. El cliente genera y envía placas." |
| ¿Por qué la recepción está en C++? | "También la pide la rúbrica. El servidor de sockets vive en `src/red/`, escrito en C++, embebido vía SWIG en el proceso Python." |
| ¿Cómo usa Python la librería? | "`import parqueadero_core`. Es un módulo SWIG que envuelve clases C++; cada método Python ejecuta código C++ directamente." |
| ¿Cómo libera una celda? | "Cuando llega una placa que ya está en alguna celda, `procesarPlaca` recorre las celdas, encuentra la que tiene esa placa, llama `liberar()` y registra un evento `Salida`." |
| ¿Cómo se demuestra entre dos PCs? | "El cliente acepta `--ip` y `--puerto` por línea de comandos. Cambiando la IP a la de PC 2, el mismo binario funciona en red." |
