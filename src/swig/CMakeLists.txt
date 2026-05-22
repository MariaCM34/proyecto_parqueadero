find_package(SWIG REQUIRED)
find_package(Python3 REQUIRED COMPONENTS Interpreter Development)
include(UseSWIG)

# Los .py de SWIG y el binario .pyd / .so quedan juntos en build/python
# para que un solo PYTHONPATH alcance el modulo desde el visualizador.
set(CMAKE_SWIG_OUTDIR ${CMAKE_BINARY_DIR}/python)

set_source_files_properties(parqueadero.i PROPERTIES CPLUSPLUS ON)

# SWIG necesita resolver los #include "tipo_evento.hpp" etc del .i:
# se pasa via la propiedad INCLUDE_DIRECTORIES del source.
set_property(SOURCE parqueadero.i PROPERTY INCLUDE_DIRECTORIES
    ${CMAKE_SOURCE_DIR}/src/nucleo
    ${CMAKE_SOURCE_DIR}/src/red
)

swig_add_library(parqueadero_core
    LANGUAGE python
    SOURCES parqueadero.i
)

target_include_directories(parqueadero_core PRIVATE
    ${CMAKE_SOURCE_DIR}/src/nucleo
    ${CMAKE_SOURCE_DIR}/src/red
)

target_link_libraries(parqueadero_core PRIVATE
    parqueadero_nucleo
    parqueadero_red
    Python3::Module
)

# Linkar estaticamente el runtime de GCC y libstdc++ para que el .pyd no
# dependa de DLLs externas (libgcc_s_seh-1.dll, libstdc++-6.dll,
# libwinpthread-1.dll) que Python 3.8+ ya no busca por PATH al cargar
# extensiones nativas. Esto hace el binding portable: copiarlo a otra
# maquina con Python equivalente y funciona sin instalacion adicional.
if(MINGW OR (CMAKE_CXX_COMPILER_ID STREQUAL "GNU" AND WIN32))
    # Linkado estatico de libgcc y libstdc++ para que el .pyd no dependa
    # de las DLL de GCC. libwinpthread queda dinamica y se copia al
    # directorio del modulo como paso post-build (ver mas abajo).
    target_link_options(parqueadero_core PRIVATE
        -static-libgcc
        -static-libstdc++
    )

    # Python 3.8+ en Windows no busca DLL en PATH al cargar extensiones
    # nativas. Copiamos las DLL de runtime que aun queden (winpthread)
    # al directorio donde queda el .pyd: el cargador de Windows las
    # encuentra automaticamente en la misma carpeta del modulo.
    set(_msys_bin "C:/msys64/ucrt64/bin")
    set(_dlls_runtime
        "${_msys_bin}/libwinpthread-1.dll"
    )
    foreach(_dll IN LISTS _dlls_runtime)
        if(EXISTS "${_dll}")
            add_custom_command(TARGET parqueadero_core POST_BUILD
                COMMAND ${CMAKE_COMMAND} -E copy_if_different
                    "${_dll}"
                    "$<TARGET_FILE_DIR:parqueadero_core>"
                COMMENT "Copiando ${_dll} junto al binding"
            )
        endif()
    endforeach()
endif()

# El binario va al mismo directorio que el .py generado por SWIG.
set_target_properties(parqueadero_core PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/python
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/python
)

# Suprimir warnings ruidosos de SWIG sobre clases con miembros
# no copiables (std::mutex / std::thread / std::atomic) que son
# privados y no se exponen. SWIG W503 / W509 / W315.
if(MSVC)
    target_compile_options(parqueadero_core PRIVATE /wd4101 /wd4244 /wd4267)
else()
    target_compile_options(parqueadero_core PRIVATE -Wno-unused-function -Wno-deprecated-declarations)
endif()
