#include "celda_parqueadero.hpp"

#include <stdexcept>

namespace parqueadero {

CeldaParqueadero::CeldaParqueadero(int numero)
    : numero_(numero), ocupada_(false), placa_() {}

int CeldaParqueadero::getNumero() const { return numero_; }
bool CeldaParqueadero::estaOcupada() const { return ocupada_; }
const std::string& CeldaParqueadero::getPlaca() const { return placa_; }

void CeldaParqueadero::ocupar(const std::string& placa) {
    if (ocupada_) {
        throw std::logic_error("Celda ya ocupada");
    }
    placa_ = placa;
    ocupada_ = true;
}

void CeldaParqueadero::liberar() {
    placa_.clear();
    ocupada_ = false;
}

}
