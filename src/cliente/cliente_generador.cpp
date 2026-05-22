#include "cliente_generador.hpp"

#ifdef _WIN32
  #include <winsock2.h>
  #include <ws2tcpip.h>
#else
  #include <arpa/inet.h>
  #include <netinet/in.h>
  #include <sys/socket.h>
  #include <unistd.h>
#endif

#include <chrono>
#include <cstdio>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <thread>
#include <utility>

namespace parqueadero {

namespace {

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

constexpr int REINTENTO_SEGUNDOS = 3;

}  // namespace

ClienteGenerador::ClienteGenerador(std::string ipServidor,
                                   int puerto,
                                   int intervaloSegundos,
                                   Modo modo,
                                   unsigned semilla)
    : ipServidor_(std::move(ipServidor))
    , puerto_(puerto)
    , intervaloSegundos_(intervaloSegundos)
    , modo_(modo)
    , socketCliente_(SOCKET_INVALIDO)
    , generadorPlacas_(semilla)
    , motor_(semilla)
    , indiceDemo_(0)
    , contadorLlenado_(0)
    , ejecutando_(false) {
    // Secuencia guionada para sustentacion. Provoca todos los eventos clave:
    // Entradas iniciales, Salidas por repeticion, y (si capacidad <= 3)
    // Rechazos por lleno.
    demoSecuencia_ = {
        "ABC123",  // Entrada
        "DEF456",  // Entrada
        "GHI789",  // Entrada
        "JKL012",  // Entrada o Rechazo (depende de capacidad)
        "ABC123",  // Salida
        "MNO345",  // Entrada
        "PQR678",  // Entrada o Rechazo
        "DEF456",  // Salida
        "STU901",  // Entrada
        "VWX234",  // Entrada o Rechazo
    };
}

std::string ClienteGenerador::horaActual() {
    const auto ahora = std::chrono::system_clock::now();
    const std::time_t t = std::chrono::system_clock::to_time_t(ahora);
    std::tm tm{};
#ifdef _WIN32
    localtime_s(&tm, &t);
#else
    localtime_r(&t, &tm);
#endif
    std::ostringstream oss;
    oss << std::put_time(&tm, "%Y-%m-%d %H:%M:%S");
    return oss.str();
}

bool ClienteGenerador::conectar() {
    if (socketCliente_ != SOCKET_INVALIDO) {
        cerrar(socketCliente_);
        socketCliente_ = SOCKET_INVALIDO;
    }
    socketCliente_ = static_cast<socket_t>(::socket(AF_INET, SOCK_STREAM, 0));
    if (socketCliente_ == SOCKET_INVALIDO) {
        return false;
    }

    sockaddr_in direccion{};
    direccion.sin_family = AF_INET;
    direccion.sin_port = htons(static_cast<std::uint16_t>(puerto_));
    if (inet_pton(AF_INET, ipServidor_.c_str(), &direccion.sin_addr) != 1) {
        cerrar(socketCliente_);
        socketCliente_ = SOCKET_INVALIDO;
        return false;
    }

    if (::connect(static_cast<int>(socketCliente_),
                  reinterpret_cast<sockaddr*>(&direccion),
                  sizeof(direccion)) < 0) {
        cerrar(socketCliente_);
        socketCliente_ = SOCKET_INVALIDO;
        return false;
    }
    return true;
}

bool ClienteGenerador::enviar(const std::string& placa, const std::string& hora) {
    const std::string payload = serializarMensaje(placa, hora);
    return enviarConFraming(socketCliente_, payload);
}

std::string ClienteGenerador::siguientePlaca() {
    if (modo_ == Modo::Demo) {
        if (demoSecuencia_.empty()) {
            return "AAA000";
        }
        const std::string p = demoSecuencia_[indiceDemo_ % demoSecuencia_.size()];
        ++indiceDemo_;
        return p;
    }
    if (modo_ == Modo::Llenado) {
        // Genera placas unicas secuenciales: AAA001, AAA002, ...
        // Pensado para ocupar todas las celdas del parqueadero sin repetir.
        ++contadorLlenado_;
        char buf[8];
        std::snprintf(buf, sizeof(buf), "AAA%03d", contadorLlenado_);
        return std::string(buf);
    }
    // Modo aleatorio: 70% nueva / 30% reuso (DEC-T-08).
    std::uniform_real_distribution<double> dist01(0.0, 1.0);
    const bool reusar = !historicoPlacas_.empty() && dist01(motor_) < 0.3;
    if (reusar) {
        std::uniform_int_distribution<std::size_t> idx(0, historicoPlacas_.size() - 1);
        return historicoPlacas_[idx(motor_)];
    }
    std::string nueva = generadorPlacas_.generarPlaca();
    historicoPlacas_.push_back(nueva);
    if (historicoPlacas_.size() > 40) {
        historicoPlacas_.erase(historicoPlacas_.begin());
    }
    return nueva;
}

void ClienteGenerador::iniciar(int maxEventos) {
    ejecutando_.store(true);
    int enviados = 0;
    int intento = 0;

    while (ejecutando_.load()) {
        if (!conectar()) {
            ++intento;
            std::cerr << "[cliente] no se pudo conectar a " << ipServidor_
                      << ":" << puerto_ << " (intento " << intento
                      << "), reintentando en " << REINTENTO_SEGUNDOS << " s\n";
            std::cout.flush();
            std::this_thread::sleep_for(std::chrono::seconds(REINTENTO_SEGUNDOS));
            continue;
        }
        const char* nombre_modo =
            (modo_ == Modo::Demo) ? "demo" :
            (modo_ == Modo::Llenado) ? "llenado" : "aleatorio";
        std::cout << "[cliente] conectado a " << ipServidor_ << ":" << puerto_
                  << " | modo=" << nombre_modo
                  << " | intervalo=" << intervaloSegundos_ << "s\n";
        std::cout.flush();
        intento = 0;

        while (ejecutando_.load()) {
            const std::string placa = siguientePlaca();
            const std::string hora = horaActual();
            std::cout << "[cliente] envia " << placa << " " << hora << "\n";
            std::cout.flush();

            if (!enviar(placa, hora)) {
                std::cerr << "[cliente] envio fallido; reintentando conexion\n";
                std::cout.flush();
                cerrar(socketCliente_);
                socketCliente_ = SOCKET_INVALIDO;
                break;
            }
            ++enviados;

            if (maxEventos > 0 && enviados >= maxEventos) {
                std::cout << "[cliente] alcanzado max-eventos=" << maxEventos << "\n";
                std::cout.flush();
                ejecutando_.store(false);
                break;
            }
            std::this_thread::sleep_for(std::chrono::seconds(intervaloSegundos_));
        }
    }

    if (socketCliente_ != SOCKET_INVALIDO) {
        cerrar(socketCliente_);
        socketCliente_ = SOCKET_INVALIDO;
    }
}

void ClienteGenerador::detener() {
    ejecutando_.store(false);
    if (socketCliente_ != SOCKET_INVALIDO) {
        cerrar(socketCliente_);
        socketCliente_ = SOCKET_INVALIDO;
    }
}

}  // namespace parqueadero
