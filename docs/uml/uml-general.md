# UML General - Sistema de Parqueadero

> Diagrama Mermaid único que resume todo el sistema en una sola vista: procesos, componentes, comunicación, núcleo y reglas de negocio. Sirve como **contrato visual** para la implementación. Los `.puml` complementarios (componentes, clases, secuencia, despliegue) detallan cada vista; este archivo da la mirada completa.

```mermaid
flowchart LR
    %% =========================================================
    %% UML General - Sistema de Parqueadero
    %% =========================================================

    subgraph PC1["PC 1 - Equipo Cliente"]
        ClienteExe["ClienteGenerador.exe<br/>(Proceso C++)"]

        subgraph ClienteCPP["Módulo Cliente C++"]
            ClienteGenerador["ClienteGenerador"]
            GeneradorPlacas["GeneradorPlacas"]
            ConfigCliente["config-cliente.ini<br/>ip_servidor<br/>puerto_servidor<br/>intervalo_segundos"]
        end

        ClienteExe --> ClienteGenerador
        ClienteGenerador --> GeneradorPlacas
        ClienteGenerador --> ConfigCliente
    end

    subgraph RED["Red LAN o WiFi"]
        SocketTCP["Socket TCP<br/>placa + hora"]
    end

    subgraph PC2["PC 2 - Equipo Servidor + Visualizador"]
        VisualizadorPy["VisualizadorParqueadero.py<br/>(Proceso Python)"]

        subgraph GUI["Interfaz Gráfica Python"]
            VentanaPrincipal["VentanaPrincipal"]
            MapaCeldas["MapaCeldas"]
            PanelEventos["PanelEventos"]
            PanelMetricas["PanelMetricas"]
        end

        subgraph LibreriaDinamica["parqueadero_core.pyd o .so<br/>Librería dinámica importable desde Python"]
            PuenteParqueadero["PuenteParqueadero<br/>(SWIG)"]

            subgraph CPPServidor["Servidor C++ embebido en la librería"]
                ServidorParqueadero["ServidorParqueadero"]
            end

            subgraph NucleoCPP["NúcleoParqueadero C++"]
                GestorParqueadero["GestorParqueadero"]
                CeldaParqueadero["CeldaParqueadero"]
                EventoParqueadero["EventoParqueadero"]
                RegistroEventos["RegistroEventos"]
                TipoEvento["TipoEvento<br/>Entrada<br/>Salida"]
            end
        end

        VisualizadorPy --> VentanaPrincipal
        VentanaPrincipal --> MapaCeldas
        VentanaPrincipal --> PanelEventos
        VentanaPrincipal --> PanelMetricas

        VisualizadorPy -->|"import parqueadero_core"| LibreriaDinamica
        LibreriaDinamica --> PuenteParqueadero
        PuenteParqueadero --> ServidorParqueadero
        PuenteParqueadero --> GestorParqueadero

        ServidorParqueadero -->|"procesarPlaca(placa, hora)"| GestorParqueadero
        GestorParqueadero -->|"contiene 1..*"| CeldaParqueadero
        GestorParqueadero -->|"usa"| RegistroEventos
        RegistroEventos -->|"almacena 0..*"| EventoParqueadero
        EventoParqueadero -->|"tiene"| TipoEvento

        MapaCeldas -->|"consulta celdas"| GestorParqueadero
        PanelEventos -->|"consulta historial"| RegistroEventos
        PanelMetricas -->|"consulta ocupación"| GestorParqueadero
    end

    ClienteGenerador -->|"envía cada 2 o 5 segundos"| SocketTCP
    SocketTCP -->|"recibe placa + hora"| ServidorParqueadero

    ReglaNueva["Regla 1:<br/>Si la placa no existe,<br/>ocupa una celda libre<br/>y registra Entrada"]

    ReglaRepetida["Regla 2:<br/>Si la placa ya existe,<br/>libera la celda asociada<br/>y registra Salida"]

    ReglaLleno["Regla 3:<br/>Si no hay celdas libres,<br/>se registra evento rechazado<br/>y el sistema continúa"]

    GestorParqueadero -.-> ReglaNueva
    GestorParqueadero -.-> ReglaRepetida
    GestorParqueadero -.-> ReglaLleno

    NotaSWIG["SWIG genera el wrapper C++<br/>y permite que Python importe<br/>la librería dinámica parqueadero_core"]

    NotaProcesos["Hay dos procesos principales:<br/>1. ClienteGenerador.exe en C++<br/>2. VisualizadorParqueadero.py en Python<br/><br/>La recepción por socket la realiza<br/>ServidorParqueadero en C++ dentro<br/>de la librería dinámica"]

    PuenteParqueadero -.-> NotaSWIG
    VisualizadorPy -.-> NotaProcesos
```

## Cómo leerlo

- **Cajas con borde sólido (PC1, PC2):** nodos físicos (máquinas).
- **Subgrafos internos (ClienteCPP, GUI, LibreriaDinamica, NucleoCPP):** agrupaciones lógicas dentro de cada nodo.
- **Flechas sólidas (`-->`):** dependencia o llamada en tiempo de ejecución.
- **Flechas con etiqueta (`-->|texto|`):** misma dependencia con la operación o anotación.
- **Flechas punteadas (`-.->`):** anotación, regla de negocio o nota; no es llamada.
- **Caja `Socket TCP`:** representa el canal de red entre los dos procesos. El cliente lo envía, `ServidorParqueadero` (C++ dentro de la librería) lo recibe.

## Reglas obligatorias representadas

1. **Placa nueva** → ocupa la primera celda libre y se registra evento de tipo `Entrada`.
2. **Placa repetida** → libera la celda asociada y se registra evento de tipo `Salida`.
3. **Parqueadero lleno** + placa nueva → se registra evento rechazado y el sistema continúa sin caer.
