#include "generador_placas.hpp"

namespace parqueadero {

GeneradorPlacas::GeneradorPlacas(unsigned semilla)
    : motor_(semilla)
    , distLetra_(0, 25)
    , distDigito_(0, 9) {}

std::string GeneradorPlacas::generarPlaca() {
    std::string placa;
    placa.reserve(6);
    for (int i = 0; i < 3; ++i) {
        placa.push_back(static_cast<char>('A' + distLetra_(motor_)));
    }
    for (int i = 0; i < 3; ++i) {
        placa.push_back(static_cast<char>('0' + distDigito_(motor_)));
    }
    return placa;
}

}
