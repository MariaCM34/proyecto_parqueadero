#pragma once

#include <string>

namespace parqueadero {

class CeldaParqueadero {
public:
    CeldaParqueadero() = default;  // requerido por std::vector via SWIG
    explicit CeldaParqueadero(int numero);

    int getNumero() const;
    bool estaOcupada() const;
    const std::string& getPlaca() const;

    void ocupar(const std::string& placa);
    void liberar();

private:
    int numero_ = 0;
    bool ocupada_ = false;
    std::string placa_;
};

}
