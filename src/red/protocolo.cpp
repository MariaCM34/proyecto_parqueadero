#include "protocolo.hpp"

#ifdef _WIN32
  #include <winsock2.h>
  #include <ws2tcpip.h>
#else
  #include <arpa/inet.h>
  #include <sys/socket.h>
  #include <unistd.h>
#endif

#include <algorithm>
#include <cstdint>
#include <regex>

namespace parqueadero {

const char* descripcion(ResultadoValidacion r) {
    switch (r) {
        case ResultadoValidacion::Ok: return "OK";
        case ResultadoValidacion::PayloadVacio: return "payload vacio";
        case ResultadoValidacion::PayloadDemasiadoGrande: return "payload > 256 bytes";
        case ResultadoValidacion::SeparadorFaltante: return "separador | faltante";
        case ResultadoValidacion::FormatoPlaca: return "formato de placa invalido";
        case ResultadoValidacion::FormatoHora: return "formato de hora invalido";
    }
    return "desconocido";
}

std::string serializarMensaje(const std::string& placa, const std::string& hora) {
    return placa + "|" + hora;
}

ResultadoValidacion parsearMensaje(const std::string& payload, MensajeParqueadero& salida) {
    if (payload.empty()) {
        return ResultadoValidacion::PayloadVacio;
    }
    if (payload.size() > TAMANO_MAXIMO_PAYLOAD) {
        return ResultadoValidacion::PayloadDemasiadoGrande;
    }

    const auto pos = payload.find('|');
    if (pos == std::string::npos) {
        return ResultadoValidacion::SeparadorFaltante;
    }

    const std::string placa = payload.substr(0, pos);
    const std::string hora = payload.substr(pos + 1);

    static const std::regex patronPlaca("^[A-Z]{3}[0-9]{3}$");
    if (!std::regex_match(placa, patronPlaca)) {
        return ResultadoValidacion::FormatoPlaca;
    }

    static const std::regex patronHora(
        "^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$");
    if (!std::regex_match(hora, patronHora)) {
        return ResultadoValidacion::FormatoHora;
    }

    salida.placa = placa;
    salida.hora = hora;
    return ResultadoValidacion::Ok;
}

namespace {

#ifdef _WIN32
int sendBytes(socket_t s, const char* data, int len) {
    return ::send(static_cast<SOCKET>(s), data, len, 0);
}
int recvBytes(socket_t s, char* data, int len) {
    return ::recv(static_cast<SOCKET>(s), data, len, 0);
}
#else
int sendBytes(socket_t s, const char* data, int len) {
    return static_cast<int>(::send(static_cast<int>(s), data,
                                   static_cast<size_t>(len), 0));
}
int recvBytes(socket_t s, char* data, int len) {
    return static_cast<int>(::recv(static_cast<int>(s), data,
                                   static_cast<size_t>(len), 0));
}
#endif

bool enviarTodo(socket_t s, const char* data, std::size_t total) {
    std::size_t enviados = 0;
    while (enviados < total) {
        const int restante = static_cast<int>(std::min<std::size_t>(
            total - enviados, static_cast<std::size_t>(INT32_MAX)));
        const int n = sendBytes(s, data + enviados, restante);
        if (n <= 0) {
            return false;
        }
        enviados += static_cast<std::size_t>(n);
    }
    return true;
}

bool recibirTodo(socket_t s, char* data, std::size_t total) {
    std::size_t recibidos = 0;
    while (recibidos < total) {
        const int restante = static_cast<int>(std::min<std::size_t>(
            total - recibidos, static_cast<std::size_t>(INT32_MAX)));
        const int n = recvBytes(s, data + recibidos, restante);
        if (n <= 0) {
            return false;
        }
        recibidos += static_cast<std::size_t>(n);
    }
    return true;
}

}  // namespace

bool enviarConFraming(socket_t s, const std::string& payload) {
    if (payload.size() > TAMANO_MAXIMO_PAYLOAD) {
        return false;
    }
    const std::uint32_t len = static_cast<std::uint32_t>(payload.size());
    std::uint8_t prefijo[4];
    prefijo[0] = static_cast<std::uint8_t>((len >> 24) & 0xFF);
    prefijo[1] = static_cast<std::uint8_t>((len >> 16) & 0xFF);
    prefijo[2] = static_cast<std::uint8_t>((len >> 8) & 0xFF);
    prefijo[3] = static_cast<std::uint8_t>(len & 0xFF);
    if (!enviarTodo(s, reinterpret_cast<const char*>(prefijo), 4)) {
        return false;
    }
    if (len == 0) {
        return true;
    }
    return enviarTodo(s, payload.data(), payload.size());
}

ResultadoRecepcion recibirConFraming(socket_t s, std::string& salida) {
    std::uint8_t prefijo[4];
    if (!recibirTodo(s, reinterpret_cast<char*>(prefijo), 4)) {
        return ResultadoRecepcion::CerradoPorRemoto;
    }
    const std::uint32_t len =
        (static_cast<std::uint32_t>(prefijo[0]) << 24)
        | (static_cast<std::uint32_t>(prefijo[1]) << 16)
        | (static_cast<std::uint32_t>(prefijo[2]) << 8)
        | (static_cast<std::uint32_t>(prefijo[3]));
    if (len > TAMANO_MAXIMO_PAYLOAD) {
        return ResultadoRecepcion::LongitudInvalida;
    }
    salida.resize(len);
    if (len == 0) {
        return ResultadoRecepcion::Ok;
    }
    if (!recibirTodo(s, salida.data(), len)) {
        return ResultadoRecepcion::CerradoPorRemoto;
    }
    return ResultadoRecepcion::Ok;
}

}  // namespace parqueadero
