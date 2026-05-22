add_executable(cliente_generador
    cliente_generador.hpp
    cliente_generador.cpp
    main_cliente.cpp
)

target_link_libraries(cliente_generador PRIVATE parqueadero_red)
