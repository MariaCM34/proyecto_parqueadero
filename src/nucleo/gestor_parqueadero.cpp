#include "gestor_parqueadero.hpp"

#include <stdexcept>

namespace parqueadero {

GestorParqueadero::GestorParqueadero(int capacidad)
    : capacidad_(capacidad) {
    if (capacidad <= 0) {
        throw std::invalid_argument("La capacidad debe ser mayor que cero");
    }
    celdas_.reserve(static_cast<std::size_t>(capacidad));
    for (int i = 1; i <= capacidad; ++i) {
        celdas_.emplace_back(i);
    }
}

EventoParqueadero GestorParqueadero::procesarPlaca(const std::string& placa,
                                                   const std::string& hora) {
    std::lock_guard<std::mutex> guard(mutex_);

    // La placa ya esta en alguna celda -> liberar y registrar Salida.
    for (auto& celda : celdas_) {
        if (celda.estaOcupada() && celda.getPlaca() == placa) {
            const int numero = celda.getNumero();
            celda.liberar();
            EventoParqueadero evento(placa, hora, numero, TipoEvento::Salida);
            registro_.registrar(evento);
            return evento;
        }
    }

    // Hay celda libre -> ocupar y registrar Entrada.
    for (auto& celda : celdas_) {
        if (!celda.estaOcupada()) {
            celda.ocupar(placa);
            const int numero = celda.getNumero();
            EventoParqueadero evento(placa, hora, numero, TipoEvento::Entrada);
            registro_.registrar(evento);
            return evento;
        }
    }

    // Parqueadero lleno -> registrar Rechazado sin alterar celdas.
    EventoParqueadero evento(placa, hora, -1, TipoEvento::Rechazado);
    registro_.registrar(evento);
    return evento;
}

std::vector<CeldaParqueadero> GestorParqueadero::obtenerCeldas() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return celdas_;
}

std::vector<EventoParqueadero> GestorParqueadero::obtenerHistorial() const {
    std::lock_guard<std::mutex> guard(mutex_);
    return registro_.obtenerHistorial();
}

int GestorParqueadero::buscarCeldaPorPlaca(const std::string& placa) const {
    std::lock_guard<std::mutex> guard(mutex_);
    for (const auto& celda : celdas_) {
        if (celda.estaOcupada() && celda.getPlaca() == placa) {
            return celda.getNumero();
        }
    }
    return -1;
}

int GestorParqueadero::buscarCeldaLibre() const {
    std::lock_guard<std::mutex> guard(mutex_);
    for (const auto& celda : celdas_) {
        if (!celda.estaOcupada()) {
            return celda.getNumero();
        }
    }
    return -1;
}

int GestorParqueadero::capacidadTotal() const {
    return capacidad_;
}

int GestorParqueadero::ocupacionActual() const {
    std::lock_guard<std::mutex> guard(mutex_);
    int total = 0;
    for (const auto& celda : celdas_) {
        if (celda.estaOcupada()) {
            ++total;
        }
    }
    return total;
}

}
