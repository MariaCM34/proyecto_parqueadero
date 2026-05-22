// Servidor standalone temporal de FASE 4: levanta GestorParqueadero +
// ServidorParqueadero en C++ puro, sin SWIG ni GUI. En FASE 5+ este
// proceso queda reemplazado por el visualizador Python que carga
// parqueadero_core via SWIG.

#include <atomic>
#include <chrono>
#include <csignal>
#include <cstdlib>
#include <exception>
#include <iostream>
#include <stdexcept>
#include <string>
#include <thread>

#ifdef _WIN32
  #include <winsock2.h>
#endif

#include "gestor_parqueadero.hpp"
#include "servidor_parqueadero.hpp"

namespace {

std::atomic<bool> gSeguir{true};

void manejadorSenal(int) {
    gSeguir.store(false);
}

class InicializadorRed {
public:
    InicializadorRed() {
#ifdef _WIN32
        WSADATA wsa;
        if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0) {
            throw std::runtime_error("WSAStartup fallo");
        }
#endif
    }
    ~InicializadorRed() {
#ifdef _WIN32
        WSACleanup();
#endif
    }
};

void imprimirAyuda() {
    std::cout
        << "Uso: servidor_parqueadero_demo [opciones]\n"
        << "  --puerto <n>           puerto TCP (default 5555)\n"
        << "  --capacidad <n>        celdas del parqueadero (default 20)\n"
        << "  --auto-detener <s>     se detiene tras N segundos (default infinito)\n"
        << "  --ayuda                muestra esta ayuda\n";
}

}  // namespace

int main(int argc, char* argv[]) {
    try {
        InicializadorRed init;

        int puerto = 5555;
        int capacidad = 20;
        int autoDetenerSegundos = -1;

        auto siguiente = [&](int& i, const char* nombre) -> std::string {
            if (i + 1 >= argc) {
                std::cerr << "Falta argumento para " << nombre << "\n";
                std::exit(2);
            }
            return argv[++i];
        };

        for (int i = 1; i < argc; ++i) {
            const std::string arg = argv[i];
            if (arg == "--puerto") {
                puerto = std::stoi(siguiente(i, "--puerto"));
            } else if (arg == "--capacidad") {
                capacidad = std::stoi(siguiente(i, "--capacidad"));
            } else if (arg == "--auto-detener") {
                autoDetenerSegundos = std::stoi(siguiente(i, "--auto-detener"));
            } else if (arg == "--ayuda" || arg == "-h" || arg == "--help") {
                imprimirAyuda();
                return 0;
            } else {
                std::cerr << "Argumento desconocido: " << arg << "\n";
                imprimirAyuda();
                return 2;
            }
        }

        std::signal(SIGINT, manejadorSenal);
        std::signal(SIGTERM, manejadorSenal);

        parqueadero::GestorParqueadero gestor(capacidad);
        parqueadero::ServidorParqueadero servidor(puerto, gestor);

        servidor.iniciar();
        std::cout << "[main_servidor] Ctrl-C para detener (o --auto-detener)\n";
        std::cout.flush();

        const auto inicio = std::chrono::steady_clock::now();
        while (gSeguir.load()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(200));
            if (autoDetenerSegundos > 0) {
                const auto delta = std::chrono::steady_clock::now() - inicio;
                if (delta >= std::chrono::seconds(autoDetenerSegundos)) {
                    std::cout << "[main_servidor] auto-detener tras "
                              << autoDetenerSegundos << " s\n";
                    break;
                }
            }
        }

        std::cout << "[main_servidor] deteniendo servidor...\n";
        std::cout.flush();
        servidor.detener();
        std::cout << "[main_servidor] terminado limpio. Eventos en historial: "
                  << gestor.obtenerHistorial().size() << "\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "[main_servidor][fatal] " << e.what() << "\n";
        return 1;
    }
}
