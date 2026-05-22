#include <atomic>
#include <csignal>
#include <cstdlib>
#include <exception>
#include <iostream>
#include <string>

#ifdef _WIN32
  #include <winsock2.h>
#endif

#include "cliente_generador.hpp"

namespace {

parqueadero::ClienteGenerador* gCliente = nullptr;

void manejadorSenal(int) {
    if (gCliente) {
        gCliente->detener();
    }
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
        << "Uso: cliente_generador [opciones]\n"
        << "  --ip <ip>          IP del servidor (default 127.0.0.1)\n"
        << "  --puerto <n>       puerto del servidor (default 5555)\n"
        << "  --intervalo <s>    segundos entre envios, rango [2,5] (default 3)\n"
        << "  --modo <m>         demo | aleatorio | llenado (default demo)\n"
        << "                     llenado = AAA001..AAA999 unicas, llena celdas\n"
        << "  --max-eventos <n>  termina tras N envios exitosos (default infinito)\n"
        << "  --semilla <n>      semilla del generador (default 42)\n"
        << "  --ayuda            muestra esta ayuda\n";
}

}  // namespace

int main(int argc, char* argv[]) {
    try {
        InicializadorRed init;

        std::string ip = "127.0.0.1";
        int puerto = 5555;
        int intervalo = 3;
        int maxEventos = -1;
        unsigned semilla = 42;
        auto modo = parqueadero::ClienteGenerador::Modo::Demo;

        auto siguienteArgumento = [&](int& i, const char* nombre) -> std::string {
            if (i + 1 >= argc) {
                std::cerr << "Falta argumento para " << nombre << "\n";
                std::exit(2);
            }
            return argv[++i];
        };

        for (int i = 1; i < argc; ++i) {
            const std::string arg = argv[i];
            if (arg == "--ip") {
                ip = siguienteArgumento(i, "--ip");
            } else if (arg == "--puerto") {
                puerto = std::stoi(siguienteArgumento(i, "--puerto"));
            } else if (arg == "--intervalo") {
                intervalo = std::stoi(siguienteArgumento(i, "--intervalo"));
            } else if (arg == "--modo") {
                const std::string m = siguienteArgumento(i, "--modo");
                if (m == "aleatorio") {
                    modo = parqueadero::ClienteGenerador::Modo::Aleatorio;
                } else if (m == "llenado") {
                    modo = parqueadero::ClienteGenerador::Modo::Llenado;
                } else {
                    modo = parqueadero::ClienteGenerador::Modo::Demo;
                }
            } else if (arg == "--max-eventos") {
                maxEventos = std::stoi(siguienteArgumento(i, "--max-eventos"));
            } else if (arg == "--semilla") {
                semilla = static_cast<unsigned>(std::stoul(siguienteArgumento(i, "--semilla")));
            } else if (arg == "--ayuda" || arg == "-h" || arg == "--help") {
                imprimirAyuda();
                return 0;
            } else {
                std::cerr << "Argumento desconocido: " << arg << "\n";
                imprimirAyuda();
                return 2;
            }
        }

        if (intervalo < 2 || intervalo > 5) {
            std::cerr << "[cliente][warn] intervalo " << intervalo
                      << " fuera de [2,5]; ajustando.\n";
            if (intervalo < 2) intervalo = 2;
            if (intervalo > 5) intervalo = 5;
        }

        parqueadero::ClienteGenerador cliente(ip, puerto, intervalo, modo, semilla);
        gCliente = &cliente;
        std::signal(SIGINT, manejadorSenal);
        std::signal(SIGTERM, manejadorSenal);

        cliente.iniciar(maxEventos);
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "[cliente][fatal] " << e.what() << "\n";
        return 1;
    }
}
