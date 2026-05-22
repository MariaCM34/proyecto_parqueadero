#pragma once

#include <atomic>
#include <cstddef>
#include <random>
#include <string>
#include <vector>

#include "generador_placas.hpp"
#include "protocolo.hpp"

namespace parqueadero {

class ClienteGenerador {
public:
    enum class Modo { Demo, Aleatorio, Llenado };

    ClienteGenerador(std::string ipServidor,
                     int puerto,
                     int intervaloSegundos,
                     Modo modo,
                     unsigned semilla = 42);

    void iniciar(int maxEventos = -1);
    void detener();

private:
    bool conectar();
    bool enviar(const std::string& placa, const std::string& hora);
    std::string siguientePlaca();
    static std::string horaActual();

    std::string ipServidor_;
    int puerto_;
    int intervaloSegundos_;
    Modo modo_;
    socket_t socketCliente_;
    GeneradorPlacas generadorPlacas_;
    std::mt19937 motor_;
    std::vector<std::string> historicoPlacas_;
    std::vector<std::string> demoSecuencia_;
    std::size_t indiceDemo_;
    int contadorLlenado_;
    std::atomic<bool> ejecutando_;
};

}
