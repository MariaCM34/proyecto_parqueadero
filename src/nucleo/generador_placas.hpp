#pragma once

#include <random>
#include <string>

namespace parqueadero {

class GeneradorPlacas {
public:
    explicit GeneradorPlacas(unsigned semilla);

    std::string generarPlaca();

private:
    std::mt19937 motor_;
    std::uniform_int_distribution<int> distLetra_;
    std::uniform_int_distribution<int> distDigito_;
};

}
