# Manual de Ejecución

> Pasos exactos para construir y ejecutar el Sistema de Parqueadero desde cero, en una o dos máquinas. Todos los comandos están probados en Windows 11 + PowerShell.

---

## 1. Requisitos

Software que debe estar instalado en la máquina:

| Componente | Versión usada | Notas |
|---|---|---|
| Python | 3.14.x (`C:\Python314\python.exe`) | 3.10+ vale; Tkinter viene incluido |
| CMake | 4.3.2 (`C:\Program Files\CMake\bin`) | 3.20+ vale |
| SWIG | 4.4.1 (`C:\msys64\ucrt64\bin\swig.exe`) | 4.1+ vale |
| g++ MSYS2 UCRT64 | 15.2.0 (`C:\msys64\ucrt64\bin\g++.exe`) | toolchain de C++17 |
| GNU make | 4.4.1 (`C:\ProgramData\chocolatey\bin\make.exe`) | de Chocolatey |

> **Nota:** si tu toolchain está en otras rutas, ajusta los `-D...` de los comandos CMake en consecuencia.

---

## 2. Configurar el `PATH` temporal

Antes de cualquier comando, asegurarse de que SWIG, CMake y el compilador estén disponibles en la terminal:

```powershell
$env:Path = "C:\msys64\ucrt64\bin;C:\Program Files\CMake\bin;" + $env:Path

# Verificación rápida (debe imprimir versiones, sin errores):
cmake --version
g++ --version
swig -version
python --version
```

---

## 3. Compilar el proyecto completo

Desde la raíz del repositorio:

```powershell
cmake -S . -B build -G "MinGW Makefiles" `
    -DCMAKE_MAKE_PROGRAM="C:\ProgramData\chocolatey\bin\make.exe" `
    -DCMAKE_CXX_COMPILER="C:\msys64\ucrt64\bin\g++.exe" `
    -DCMAKE_BUILD_TYPE=Release

cmake --build build
```

Al terminar quedan:

| Artefacto | Ubicación | Rol |
|---|---|---|
| `cliente_generador.exe` | `build/src/cliente/` | proceso cliente C++ (PC 1) |
| `servidor_parqueadero_demo.exe` | `build/src/servidor/` | servidor C++ standalone (opcional, sin GUI) |
| `parqueadero_core.py` | `build/python/` | envoltorio SWIG importable |
| `_parqueadero_core.pyd` | `build/python/` | binario nativo (núcleo + servidor + SWIG) |
| `libwinpthread-1.dll` | `build/python/` | runtime requerido por el binding |

---

## 4. Ejecutar pruebas

### 4.1 Núcleo C++ (FASE 3)

```powershell
g++ -std=c++17 -Wall -Wextra -Wpedantic -O2 -o build\test_nucleo.exe `
    src\nucleo\evento_parqueadero.cpp `
    src\nucleo\celda_parqueadero.cpp `
    src\nucleo\registro_eventos.cpp `
    src\nucleo\gestor_parqueadero.cpp `
    src\nucleo\generador_placas.cpp `
    tests\nucleo\test_nucleo.cpp -Isrc\nucleo

.\build\test_nucleo.exe
```

Esperado: `=== Resultado: 41 / 41 aserciones aprobadas ===` y exit code 0.

### 4.2 Binding SWIG (FASE 5)

```powershell
$env:PYTHONPATH = "$PWD\build\python"
python tests\python\test_import_parqueadero.py
```

Esperado: `=== Resultado: 25 / 25 aserciones aprobadas ===` y exit code 0.

### 4.3 Visualizador headless (FASE 6, sin GUI)

Lanza un Gestor + Servidor desde Python sin abrir ventana, ejecuta el cliente y polea el historial igual que la GUI.

```powershell
python tests\python\test_visualizador_headless.py
```

Esperado: 10 muestras detectadas, distribución `Entradas=5 Salidas=2 Rechazos=3`, exit code 0.

---

## 5. Abrir el visualizador

```powershell
python visualizador\app\main.py
```

Parámetros opcionales:

```powershell
python visualizador\app\main.py --puerto 5555 --capacidad 20 --auto-cerrar 30
```

| Flag | Default | Descripción |
|---|---|---|
| `--puerto N` | 5555 | puerto TCP del servidor embebido |
| `--capacidad N` | 20 | número de celdas (DEC-T-02). **Bajar a 3 para demostrar Rechazado en demo.** |
| `--auto-cerrar SEG` | 0 | cierra automáticamente la GUI tras N segundos (útil para tests). |

La GUI:
1. Localiza `build/python/` y carga `parqueadero_core`.
2. Crea `GestorParqueadero(capacidad)` y `ServidorParqueadero(puerto, gestor)`.
3. Arranca el servidor C++ embebido en su propio hilo.
4. Refresca cada 300 ms.

---

## 6. Lanzar el cliente generador

En **otra terminal** (misma máquina o segunda PC):

### 6.1 Modo demo (secuencia guionada)

```powershell
.\build\src\cliente\cliente_generador.exe `
    --puerto 5555 --modo demo --intervalo 2 --max-eventos 10
```

Envía 10 placas en ~20 segundos. Con `capacidad=3` produce 5 Entradas, 2 Salidas y 3 Rechazos.

### 6.2 Modo aleatorio realista

```powershell
.\build\src\cliente\cliente_generador.exe `
    --puerto 5555 --modo aleatorio --intervalo 3
```

Genera placas con distribución 70 % nueva / 30 % reuso (DEC-T-08). Corre indefinidamente hasta `Ctrl-C`.

### 6.3 Modo llenado (ocupar todas las celdas)

```powershell
.\build\src\cliente\cliente_generador.exe `
    --puerto 5555 --modo llenado --intervalo 2 --max-eventos 20
```

Envía placas únicas secuenciales (`AAA001`, `AAA002`, …) sin repetir. Con `--capacidad 20` ocupa las 20 celdas al 100 %; con capacidad menor demuestra `Rechazado` desde la celda `capacidad+1` en adelante.

### 6.3 Flags útiles

| Flag | Default | Descripción |
|---|---|---|
| `--ip <ip>` | 127.0.0.1 | IP del servidor (cámbialo en el escenario dos PCs) |
| `--puerto N` | 5555 | mismo puerto que la GUI |
| `--modo <m>` | demo | `demo` o `aleatorio` |
| `--intervalo N` | 3 | segundos entre envíos, rango [2, 5] |
| `--max-eventos N` | -1 | termina tras N envíos (-1 = infinito) |
| `--semilla N` | 42 | semilla del generador (para reproducibilidad) |

---

## 7. Ejecución en **una sola PC**

1. Abrir la GUI:
   ```powershell
   python visualizador\app\main.py --puerto 5555 --capacidad 20
   ```
2. Abrir otra terminal y lanzar el cliente:
   ```powershell
   .\build\src\cliente\cliente_generador.exe --puerto 5555 --modo demo --intervalo 2 --max-eventos 10
   ```
3. Observar la GUI: mapa de celdas cambia, historial se llena, métricas se actualizan.

---

## 8. Ejecución en **dos PCs**

### Topología

- **PC 1 (cliente):** corre `cliente_generador.exe`.
- **PC 2 (servidor + visualizador):** corre el visualizador (que tiene el servidor C++ embebido vía SWIG).

### Pasos

1. **En PC 2 (la del visualizador):**
   - Compilar el proyecto (sección 3).
   - Averiguar la IP local:
     ```powershell
     ipconfig | Select-String "IPv4"
     ```
     Anotar la IP, por ejemplo `192.168.1.50`.
   - Habilitar el puerto 5555 en el firewall de Windows (ver sección 9).
   - Abrir el visualizador:
     ```powershell
     python visualizador\app\main.py --puerto 5555 --capacidad 20
     ```

2. **En PC 1 (la del cliente):**
   - Copiar solo `cliente_generador.exe` (no hace falta más).
   - Lanzar apuntando a la IP de PC 2:
     ```powershell
     .\cliente_generador.exe --ip 192.168.1.50 --puerto 5555 `
         --modo demo --intervalo 2 --max-eventos 10
     ```

3. **Validar** que las dos PCs estén en la **misma subred** (mismo router/WiFi). Hacer ping desde PC 1 a PC 2 antes de probar:
   ```powershell
   ping 192.168.1.50
   ```

---

## 9. Qué hacer si el firewall bloquea el puerto

Si en PC 2 el visualizador escucha pero el cliente desde PC 1 no logra conectar, casi siempre es el firewall de Windows.

### Habilitar el puerto desde PowerShell (con privilegios de administrador)

```powershell
# En PC 2, abrir PowerShell como administrador
New-NetFirewallRule -DisplayName "Parqueadero TCP 5555" `
    -Direction Inbound -Protocol TCP -LocalPort 5555 -Action Allow
```

### Diagnóstico rápido

```powershell
# En PC 1: verificar que el puerto responde
Test-NetConnection -ComputerName 192.168.1.50 -Port 5555
```

Si `TcpTestSucceeded = True`, la red está OK y el cliente debe conectar. Si `False`, revisar:
1. Firewall de PC 2 (regla anterior).
2. Antivirus que esté bloqueando el ejecutable.
3. Ambas máquinas en la misma subred.

### Plan B (si la red sigue dando guerra)

Correr todo en una sola máquina con `--ip 127.0.0.1`. La rúbrica de comunicación entre PCs se demuestra con el diseño y los diagramas, no exclusivamente con la ejecución física en dos máquinas.

---

## 10. Detener todo

- **GUI:** botón `X` de la ventana (muestra resumen modal antes de cerrar). Cierre limpio: detiene el servidor C++, hace `join` del hilo, libera el socket.
- **Cliente:** `Ctrl-C` en su terminal. Si quedó colgado en reintentos (servidor caído), `Ctrl-C` también lo termina limpio.
- **Procesos zombi:** verificar con `Get-Process python,cliente_generador,servidor_parqueadero_demo`; matar con `Stop-Process -Id <pid> -Force` si hace falta.
