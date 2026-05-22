#include "evento_parqueadero.hpp"

#include <utility>

namespace parqueadero {

EventoParqueadero::EventoParqueadero(std::string placa,
                                     std::string hora,
                                     int numeroCelda,
                                     TipoEvento tipo)
    : placa_(std::move(placa))
    , hora_(std::move(hora))
    , numeroCelda_(numeroCelda)
    , tipo_(tipo) {}

const std::string& EventoParqueadero::getPlaca() const { return placa_; }
const std::string& EventoParqueadero::getHora() const { return hora_; }
int EventoParqueadero::getNumeroCelda() const { return numeroCelda_; }
TipoEvento EventoParqueadero::getTipo() const { return tipo_; }

}
