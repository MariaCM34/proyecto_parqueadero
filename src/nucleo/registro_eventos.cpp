#include "registro_eventos.hpp"

namespace parqueadero {

void RegistroEventos::registrar(const EventoParqueadero& evento) {
    eventos_.push_back(evento);
}

std::vector<EventoParqueadero> RegistroEventos::obtenerHistorial() const {
    return eventos_;
}

int RegistroEventos::cantidad() const {
    return static_cast<int>(eventos_.size());
}

}
