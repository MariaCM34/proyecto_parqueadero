add_executable(servidor_parqueadero_demo
    main_servidor.cpp
)

target_link_libraries(servidor_parqueadero_demo PRIVATE parqueadero_red)
