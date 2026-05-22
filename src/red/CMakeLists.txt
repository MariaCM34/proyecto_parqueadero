add_library(parqueadero_red STATIC
    protocolo.hpp
    protocolo.cpp
    servidor_parqueadero.hpp
    servidor_parqueadero.cpp
)

target_include_directories(parqueadero_red PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_link_libraries(parqueadero_red PUBLIC parqueadero_nucleo)

find_package(Threads REQUIRED)
target_link_libraries(parqueadero_red PUBLIC Threads::Threads)

if(WIN32)
    target_link_libraries(parqueadero_red PUBLIC ws2_32)
endif()
