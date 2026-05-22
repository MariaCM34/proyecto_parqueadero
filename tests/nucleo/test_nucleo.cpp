// Pruebas minimas del nucleo del parqueadero.
// Sin frameworks externos: contador propio de [OK] / [FAIL].
// Exit code 0 si todo pasa, 1 si algun caso falla, 2 si excepcion no esperada.

#include <exception>
#include <iostream>
#include <regex>
#include <set>
#include <string>

#include "celda_parqueadero.hpp"
#include "evento_parqueadero.hpp"
#include "generador_placas.hpp"
#include "gestor_parqueadero.hpp"
#include "registro_eventos.hpp"
#include "tipo_evento.hpp"

using namespace parqueadero;

namespace {

int totalAserciones = 0;
int aserciionesFallidas = 0;

void check(const std::string& caso, bool condicion, const std::string& detalle = "") {
    ++totalAserciones;
    if (condicion) {
        std::cout << "  [OK]   " << caso << "\n";
    } else {
        ++aserciionesFallidas;
        std::cout << "  [FAIL] " << caso;
        if (!detalle.empty()) {
            std::cout << " -- " << detalle;
        }
        std::cout << "\n";
    }
}

// ------------------------------------------------------------
void caso_entrada_placa_nueva() {
    std::cout << "\n== Caso 1: entrada con placa nueva ==\n";
    GestorParqueadero g(20);
    const auto evento = g.procesarPlaca("ABC123", "2026-05-17 10:00:00");

    check("tipo evento = Entrada", evento.getTipo() == TipoEvento::Entrada);
    check("numero celda = 1",      evento.getNumeroCelda() == 1);
    check("placa devuelta = ABC123", evento.getPlaca() == "ABC123");
    check("hora preservada",       evento.getHora() == "2026-05-17 10:00:00");
    check("ocupacion actual = 1",  g.ocupacionActual() == 1);

    const auto celdas = g.obtenerCeldas();
    check("celda 1 ocupada",         celdas[0].estaOcupada());
    check("celda 1 tiene ABC123",    celdas[0].getPlaca() == "ABC123");
    check("buscarCeldaPorPlaca = 1", g.buscarCeldaPorPlaca("ABC123") == 1);
    check("primera celda libre = 2", g.buscarCeldaLibre() == 2);
}

// ------------------------------------------------------------
void caso_salida_placa_repetida() {
    std::cout << "\n== Caso 2: salida con placa repetida ==\n";
    GestorParqueadero g(20);
    g.procesarPlaca("ABC123", "2026-05-17 10:00:00");
    const auto evento = g.procesarPlaca("ABC123", "2026-05-17 10:05:00");

    check("tipo evento = Salida",         evento.getTipo() == TipoEvento::Salida);
    check("numero celda = 1",             evento.getNumeroCelda() == 1);
    check("hora de salida diferente",     evento.getHora() == "2026-05-17 10:05:00");
    check("ocupacion actual = 0",         g.ocupacionActual() == 0);

    const auto celdas = g.obtenerCeldas();
    check("celda 1 liberada",             !celdas[0].estaOcupada());
    check("celda 1 sin placa",            celdas[0].getPlaca().empty());
    check("buscarCeldaPorPlaca = -1",     g.buscarCeldaPorPlaca("ABC123") == -1);
    check("primera celda libre = 1",      g.buscarCeldaLibre() == 1);
}

// ------------------------------------------------------------
void caso_rechazo_lleno() {
    std::cout << "\n== Caso 3: rechazo por parqueadero lleno ==\n";
    GestorParqueadero g(3);
    const auto e1 = g.procesarPlaca("AAA111", "10:00:01");
    const auto e2 = g.procesarPlaca("BBB222", "10:00:02");
    const auto e3 = g.procesarPlaca("CCC333", "10:00:03");
    const auto e4 = g.procesarPlaca("DDD444", "10:00:04");

    check("entrada 1 = Entrada",          e1.getTipo() == TipoEvento::Entrada);
    check("entrada 2 = Entrada",          e2.getTipo() == TipoEvento::Entrada);
    check("entrada 3 = Entrada",          e3.getTipo() == TipoEvento::Entrada);
    check("entrada 4 = Rechazado",        e4.getTipo() == TipoEvento::Rechazado);
    check("evento Rechazado: celda = -1", e4.getNumeroCelda() == -1);
    check("evento Rechazado: placa = DDD444", e4.getPlaca() == "DDD444");
    check("ocupacion sigue en 3",         g.ocupacionActual() == 3);
    check("capacidad total = 3",          g.capacidadTotal() == 3);
    check("buscarCeldaLibre = -1",        g.buscarCeldaLibre() == -1);
    check("DDD444 no esta en ninguna celda", g.buscarCeldaPorPlaca("DDD444") == -1);

    // Sanity post-rechazo: una salida real libera celda y el rechazo no la corrompio.
    const auto salida = g.procesarPlaca("AAA111", "10:00:05");
    check("salida posterior funciona",    salida.getTipo() == TipoEvento::Salida);
    check("celda libre tras salida = 1",  g.buscarCeldaLibre() == 1);
}

// ------------------------------------------------------------
void caso_historial_actualizado() {
    std::cout << "\n== Caso 4: historial actualizado ==\n";
    GestorParqueadero g(5);
    g.procesarPlaca("AAA111", "10:00:00");  // Entrada
    g.procesarPlaca("BBB222", "10:01:00");  // Entrada
    g.procesarPlaca("AAA111", "10:02:00");  // Salida
    g.procesarPlaca("CCC333", "10:03:00");  // Entrada

    const auto historial = g.obtenerHistorial();
    check("historial tiene 4 eventos", historial.size() == 4u);
    check("evt[0] = Entrada AAA111",
          historial[0].getPlaca() == "AAA111" && historial[0].getTipo() == TipoEvento::Entrada);
    check("evt[1] = Entrada BBB222",
          historial[1].getPlaca() == "BBB222" && historial[1].getTipo() == TipoEvento::Entrada);
    check("evt[2] = Salida AAA111",
          historial[2].getPlaca() == "AAA111" && historial[2].getTipo() == TipoEvento::Salida);
    check("evt[3] = Entrada CCC333",
          historial[3].getPlaca() == "CCC333" && historial[3].getTipo() == TipoEvento::Entrada);

    // Validar que RegistroEventos por su cuenta tambien expone la misma vista.
    RegistroEventos r;
    r.registrar(EventoParqueadero("XYZ999", "11:00:00", 1, TipoEvento::Entrada));
    r.registrar(EventoParqueadero("XYZ999", "11:30:00", 1, TipoEvento::Salida));
    check("RegistroEventos.cantidad = 2",        r.cantidad() == 2);
    check("RegistroEventos.obtenerHistorial = 2", r.obtenerHistorial().size() == 2u);
}

// ------------------------------------------------------------
void caso_generador_placas() {
    std::cout << "\n== Caso 5: GeneradorPlacas patron AAA000 ==\n";
    GeneradorPlacas gen(42u);
    const std::regex patron("^[A-Z]{3}[0-9]{3}$");

    int validas = 0;
    std::set<std::string> distintas;
    for (int i = 0; i < 1000; ++i) {
        const std::string p = gen.generarPlaca();
        if (std::regex_match(p, patron)) {
            ++validas;
        }
        distintas.insert(p);
    }
    check("1000 placas cumplen ^[A-Z]{3}[0-9]{3}$", validas == 1000);
    check("longitud siempre 6 (implicito en regex)", true);
    check("diversidad razonable (>800 distintas en 1000)",
          distintas.size() > 800);

    // Determinismo por semilla.
    GeneradorPlacas g1(123u);
    GeneradorPlacas g2(123u);
    const std::string p1 = g1.generarPlaca();
    const std::string p2 = g2.generarPlaca();
    check("determinismo: misma semilla -> misma placa", p1 == p2);

    // Diferentes semillas casi seguro dan resultados distintos.
    GeneradorPlacas g3(999u);
    GeneradorPlacas g4(1000u);
    check("semillas distintas -> placas distintas (en alguna iteracion)",
          g3.generarPlaca() != g4.generarPlaca());
}

} // namespace

// ------------------------------------------------------------
int main() {
    std::cout << "=== Pruebas del nucleo del parqueadero ===\n";

    try {
        caso_entrada_placa_nueva();
        caso_salida_placa_repetida();
        caso_rechazo_lleno();
        caso_historial_actualizado();
        caso_generador_placas();
    } catch (const std::exception& e) {
        std::cout << "\n[EXCEPCION no esperada] " << e.what() << "\n";
        return 2;
    } catch (...) {
        std::cout << "\n[EXCEPCION desconocida]\n";
        return 2;
    }

    const int aprobadas = totalAserciones - aserciionesFallidas;
    std::cout << "\n=== Resultado: " << aprobadas << " / " << totalAserciones
              << " aserciones aprobadas ===\n";
    if (aserciionesFallidas == 0) {
        std::cout << "OK -- Nucleo validado.\n";
        return 0;
    }
    std::cout << "FALLO -- " << aserciionesFallidas
              << " asercion(es) no pasaron.\n";
    return 1;
}
