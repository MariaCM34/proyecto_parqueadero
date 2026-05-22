#pragma once

#include <vector>

#include "evento_parqueadero.hpp"

namespace parqueadero {

class RegistroEventos {
public:
    void registrar(const EventoParqueadero& evento);
    std::vector<EventoParqueadero> obtenerHistorial() const;
    int cantidad() const;

private:
    std::vector<EventoParqueadero> eventos_;
};

}
