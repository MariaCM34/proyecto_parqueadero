#include "servidor_parqueadero.hpp"

#ifdef _WIN32
  #include <winsock2.h>
  #include <ws2tcpip.h>
  using socklen_t = int;
#else
  #include <arpa/inet.h>
  #include <netinet/in.h>
  #include <sys/socket.h>
  #include <unistd.h>
#endif

#include <algorithm>
#include <cstring>
#include <iostream>
#include <mutex>
#include <stdexcept>
#include <string>

namespace parqueadero {

namespace {

#ifdef _WIN32
// Inicializa Winsock una sola vez por proceso, de manera segura ante hilos.
// Necesario cuando ServidorParqueadero se carga via SWIG dentro de Python:
// no hay un InicializadorRed RAII en main() del lado de Python.
void asegurarWinsock() {
    static std::once_flag flag;
    static bool ok = false;
    std::call_once(flag, []() {
        WSADATA wsa;
        ok = (WSAStartup(MAKEWORD(2, 2), &wsa) == 0);
    });
    if (!ok) {
        throw std::runtime_error("WSAStartup fallo");
    }
}
#endif

void cerrar(socket_t s) {
    if (s == SOCKET_INVALIDO) {
        return;
    }
#ifdef _WIN32
    closesocket(static_cast<SOCKET>(s));
#else
    close(static_cast<int>(s));
#endif
}

const char* nombreTipo(TipoEvento t) {
    switch (t) {
        case TipoEvento::Entrada:   return "Entrada  ";
        case TipoEvento::Salida:    return "Salida   ";
        case TipoEvento::Rechazado: return "Rechazado";
    }
    return "?        ";
}

}  // namespace

ServidorParqueadero::ServidorParqueadero(int puerto, GestorParqueadero& gestor)
    : puerto_(puerto)
    , gestor_(gestor)
    , socketEscucha_(SOCKET_INVALIDO)
    , ejecutando_(false) {}

ServidorParqueadero::~ServidorParqueadero() {
    detener();
}

int ServidorParqueadero::puerto() const { return puerto_; }
bool ServidorParqueadero::estaActivo() const { return ejecutando_.load(); }

void ServidorParqueadero::iniciar() {
    if (ejecutando_.load()) {
        return;
    }

#ifdef _WIN32
    asegurarWinsock();
#endif

    socket_t s = static_cast<socket_t>(::socket(AF_INET, SOCK_STREAM, 0));
    if (s == SOCKET_INVALIDO) {
        throw std::runtime_error("No se pudo crear el socket del servidor");
    }

    int opcion = 1;
    ::setsockopt(static_cast<int>(s), SOL_SOCKET, SO_REUSEADDR,
                 reinterpret_cast<const char*>(&opcion), sizeof(opcion));

    sockaddr_in direccion{};
    direccion.sin_family = AF_INET;
    direccion.sin_addr.s_addr = htonl(INADDR_ANY);
    direccion.sin_port = htons(static_cast<std::uint16_t>(puerto_));

    if (::bind(static_cast<int>(s),
               reinterpret_cast<sockaddr*>(&direccion),
               sizeof(direccion)) < 0) {
        cerrar(s);
        throw std::runtime_error("No se pudo enlazar al puerto " + std::to_string(puerto_));
    }

    if (::listen(static_cast<int>(s), 4) < 0) {
        cerrar(s);
        throw std::runtime_error("No se pudo escuchar en el puerto");
    }

    socketEscucha_ = s;
    ejecutando_.store(true);
    hiloAceptacion_ = std::thread(&ServidorParqueadero::aceptarConexiones, this);
}

void ServidorParqueadero::detener() {
    if (!ejecutando_.load()) {
        return;
    }
    ejecutando_.store(false);
    socket_t s = socketEscucha_;
    socketEscucha_ = SOCKET_INVALIDO;
    cerrar(s);
    if (hiloAceptacion_.joinable()) {
        hiloAceptacion_.join();
    }
}

void ServidorParqueadero::aceptarConexiones() {
    std::cout << "[servidor] escuchando en puerto " << puerto_
              << " (capacidad=" << gestor_.capacidadTotal() << ")\n";
    std::cout.flush();

    while (ejecutando_.load()) {
        sockaddr_in addrCliente{};
        socklen_t lenAddr = sizeof(addrCliente);
        socket_t cliente = static_cast<socket_t>(
            ::accept(static_cast<int>(socketEscucha_),
                     reinterpret_cast<sockaddr*>(&addrCliente),
                     &lenAddr));
        if (cliente == SOCKET_INVALIDO) {
            if (!ejecutando_.load()) {
                break;
            }
            continue;
        }

        char ip[INET_ADDRSTRLEN]{};
        inet_ntop(AF_INET, &addrCliente.sin_addr, ip, sizeof(ip));
        std::cout << "[servidor] conexion aceptada desde " << ip
                  << ":" << ntohs(addrCliente.sin_port) << "\n";
        std::cout.flush();

        std::thread(&ServidorParqueadero::atender, this, cliente).detach();
    }
}

void ServidorParqueadero::atender(socket_t cliente) {
    std::string payload;
    while (ejecutando_.load()) {
        const auto res = recibirConFraming(cliente, payload);
        if (res != ResultadoRecepcion::Ok) {
            if (res == ResultadoRecepcion::CerradoPorRemoto) {
                std::cout << "[servidor] cliente desconectado\n";
            } else if (res == ResultadoRecepcion::LongitudInvalida) {
                std::cerr << "[servidor][warn] longitud invalida; cerrando conexion\n";
            } else {
                std::cerr << "[servidor][warn] error de socket; cerrando conexion\n";
            }
            std::cout.flush();
            break;
        }

        MensajeParqueadero mensaje;
        const auto valid = parsearMensaje(payload, mensaje);
        if (valid != ResultadoValidacion::Ok) {
            const std::size_t cap = std::min<std::size_t>(64, payload.size());
            const std::string preview = payload.substr(0, cap);
            std::cerr << "[servidor][warn] mensaje invalido ("
                      << descripcion(valid) << "); payload: \""
                      << preview << "\"\n";
            continue;  // El sistema sigue atendiendo.
        }

        const auto evento = gestor_.procesarPlaca(mensaje.placa, mensaje.hora);
        std::cout << "[" << evento.getHora() << "]  "
                  << nombreTipo(evento.getTipo())
                  << "  placa=" << evento.getPlaca();
        if (evento.getTipo() != TipoEvento::Rechazado) {
            std::cout << "  celda=" << evento.getNumeroCelda();
        } else {
            std::cout << "  (parqueadero lleno)";
        }
        std::cout << "  ocupacion="
                  << gestor_.ocupacionActual() << "/"
                  << gestor_.capacidadTotal() << "\n";
        std::cout.flush();
    }
    cerrar(cliente);
}

}  // namespace parqueadero
