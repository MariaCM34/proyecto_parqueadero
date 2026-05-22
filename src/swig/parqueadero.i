/*
 * Interfaz SWIG para exponer el nucleo C++ y el servidor de sockets al
 * visualizador Python (FASE 5). Genera el modulo parqueadero_core.
 *
 * Tipos expuestos (DEC-T-14):
 *   - TipoEvento (enum class)
 *   - EventoParqueadero, CeldaParqueadero
 *   - RegistroEventos, GestorParqueadero, GeneradorPlacas
 *   - ServidorParqueadero
 *
 * Convenciones:
 *   - Excepciones std::exception se traducen a RuntimeError en Python.
 *   - std::vector<CeldaParqueadero> y std::vector<EventoParqueadero> se
 *     instancian como VectorCeldas y VectorEventos.
 */

%module(directors="0") parqueadero_core

%{
#include "tipo_evento.hpp"
#include "evento_parqueadero.hpp"
#include "celda_parqueadero.hpp"
#include "registro_eventos.hpp"
#include "gestor_parqueadero.hpp"
#include "generador_placas.hpp"
#include "protocolo.hpp"
#include "servidor_parqueadero.hpp"
using namespace parqueadero;
%}

%include <std_string.i>
%include <std_vector.i>
%include <stdint.i>
%include <exception.i>

// Excepciones C++ -> Python RuntimeError.
%exception {
    try {
        $action
    } catch (const std::exception &e) {
        SWIG_exception(SWIG_RuntimeError, e.what());
    } catch (...) {
        SWIG_exception(SWIG_RuntimeError, "Excepcion C++ desconocida");
    }
}

// Tipos del nucleo: el orden importa para templates.
%include "tipo_evento.hpp"
%include "celda_parqueadero.hpp"
%include "evento_parqueadero.hpp"

namespace std {
    %template(VectorCeldas)  vector<parqueadero::CeldaParqueadero>;
    %template(VectorEventos) vector<parqueadero::EventoParqueadero>;
}

%include "registro_eventos.hpp"
%include "gestor_parqueadero.hpp"
%include "generador_placas.hpp"

// Capa de red: solo se expone ServidorParqueadero. El namespace de
// protocolo (socket_t, framing) no se expone porque Python no manipula
// sockets directamente; toda la red queda dentro del proceso Python.
%include "protocolo.hpp"
%include "servidor_parqueadero.hpp"
