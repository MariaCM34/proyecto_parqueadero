#pragma once

#include <cstdint>
#include <string>

namespace parqueadero {

using socket_t = std::intptr_t;
inline constexpr socket_t SOCKET_INVALIDO = -1;
inline constexpr std::size_t TAMANO_MAXIMO_PAYLOAD = 256;

struct MensajeParqueadero {
    std::string placa;
    std::string hora;
};

enum class ResultadoValidacion {
    Ok,
    PayloadVacio,
    PayloadDemasiadoGrande,
    SeparadorFaltante,
    FormatoPlaca,
    FormatoHora,
};

enum class ResultadoRecepcion {
    Ok,
    CerradoPorRemoto,
    ErrorSocket,
    LongitudInvalida,
};

const char* descripcion(ResultadoValidacion r);

// Construye un payload texto "placa|hora" desde la pareja.
std::string serializarMensaje(const std::string& placa, const std::string& hora);

// Parsea y valida un payload texto. En caso de exito llena `salida`.
ResultadoValidacion parsearMensaje(const std::string& payload, MensajeParqueadero& salida);

// Envia el payload por el socket con prefijo de 4 bytes big-endian.
bool enviarConFraming(socket_t s, const std::string& payload);

// Recibe un mensaje completo (header + payload). Bloquea hasta tenerlo o error.
ResultadoRecepcion recibirConFraming(socket_t s, std::string& salida);

}
