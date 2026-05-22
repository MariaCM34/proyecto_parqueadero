add_library(parqueadero_nucleo STATIC
    tipo_evento.hpp
    evento_parqueadero.hpp
    evento_parqueadero.cpp
    celda_parqueadero.hpp
    celda_parqueadero.cpp
    registro_eventos.hpp
    registro_eventos.cpp
    gestor_parqueadero.hpp
    gestor_parqueadero.cpp
    generador_placas.hpp
    generador_placas.cpp
)

target_include_directories(parqueadero_nucleo PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
