#pragma once

#include <string>

#include "tipo_evento.hpp"

namespace parqueadero {

class EventoParqueadero {
public:
    EventoParqueadero() = default;  // requerido por std::vector via SWIG
    EventoParqueadero(std::string placa,
                      std::string hora,
                      int numeroCelda,
                      TipoEvento tipo);

    const std::string& getPlaca() const;
    const std::string& getHora() const;
    int getNumeroCelda() const;
    TipoEvento getTipo() const;

private:
    std::string placa_;
    std::string hora_;
    int numeroCelda_ = 0;
    TipoEvento tipo_ = TipoEvento::Entrada;
};

}
