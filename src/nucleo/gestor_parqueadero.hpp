#pragma once

#include <mutex>
#include <string>
#include <vector>

#include "celda_parqueadero.hpp"
#include "evento_parqueadero.hpp"
#include "registro_eventos.hpp"

namespace parqueadero {

class GestorParqueadero {
public:
    explicit GestorParqueadero(int capacidad);

    EventoParqueadero procesarPlaca(const std::string& placa,
                                    const std::string& hora);

    std::vector<CeldaParqueadero> obtenerCeldas() const;
    std::vector<EventoParqueadero> obtenerHistorial() const;
    int buscarCeldaPorPlaca(const std::string& placa) const;
    int buscarCeldaLibre() const;
    int capacidadTotal() const;
    int ocupacionActual() const;

private:
    mutable std::mutex mutex_;
    std::vector<CeldaParqueadero> celdas_;
    RegistroEventos registro_;
    int capacidad_;
};

}
