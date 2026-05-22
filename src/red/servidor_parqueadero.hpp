#pragma once

#include <atomic>
#include <thread>

#include "gestor_parqueadero.hpp"
#include "protocolo.hpp"

namespace parqueadero {

class ServidorParqueadero {
public:
    ServidorParqueadero(int puerto, GestorParqueadero& gestor);
    ~ServidorParqueadero();

    ServidorParqueadero(const ServidorParqueadero&) = delete;
    ServidorParqueadero& operator=(const ServidorParqueadero&) = delete;

    void iniciar();
    void detener();
    bool estaActivo() const;
    int puerto() const;

private:
    void aceptarConexiones();
    void atender(socket_t cliente);

    int puerto_;
    GestorParqueadero& gestor_;
    socket_t socketEscucha_;
    std::thread hiloAceptacion_;
    std::atomic<bool> ejecutando_;
};

}
