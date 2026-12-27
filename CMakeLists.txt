cmake_minimum_required(VERSION 3.18)
project(pyemma LANGUAGES C CXX)

set(CMAKE_C_STANDARD 99)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Python REQUIRED COMPONENTS Interpreter Development.Module NumPy)
set(PYBIND11_FINDPYTHON ON)
execute_process(COMMAND "${Python_EXECUTABLE}" -m pybind11 --cmakedir
                OUTPUT_VARIABLE pybind11_DIR OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
find_package(pybind11 CONFIG REQUIRED)

# C headers / static lib shipped inside the mdtraj and deeptime wheels
function(py_query out code)
  execute_process(COMMAND "${Python_EXECUTABLE}" -c "${code}"
                  OUTPUT_VARIABLE v OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
  set(${out} "${v}" PARENT_SCOPE)
endfunction()
py_query(MDTRAJ_INC "import mdtraj; print(mdtraj.capi()['include_dir'])")
py_query(MDTRAJ_LIB "import mdtraj; print(mdtraj.capi()['lib_dir'])")
py_query(DEEPTIME_INC "import deeptime; print(deeptime.capi_includes()[0])")
find_library(THEOBALD NAMES theobald libtheobald PATHS "${MDTRAJ_LIB}" NO_DEFAULT_PATH REQUIRED)

# --- pybind11 modules
pybind11_add_module(clustering_ext pyemma/coordinates/clustering/src/clustering_module.cpp)
set_target_properties(clustering_ext PROPERTIES OUTPUT_NAME _ext)
target_include_directories(clustering_ext PRIVATE "${MDTRAJ_INC}" "${DEEPTIME_INC}")
target_link_libraries(clustering_ext PRIVATE "${THEOBALD}" Python::NumPy)
install(TARGETS clustering_ext DESTINATION pyemma/coordinates/clustering)

set(COVAR pyemma/_ext/variational/estimators/covar_c)
pybind11_add_module(_covartools ${COVAR}/covartools.cpp)
target_include_directories(_covartools PRIVATE ${COVAR})
target_link_libraries(_covartools PRIVATE Python::NumPy)
install(TARGETS _covartools DESTINATION ${COVAR})

# --- Cython modules:  cython_module(<dotted.name> <pyx> [extra C sources...])
function(cython_module dotted pyx)
  string(REPLACE "." "_" target "${dotted}")
  string(REGEX REPLACE "^.*\\." "" name "${dotted}")
  string(REGEX REPLACE "\\.[^.]*$" "" pkg "${dotted}")
  string(REPLACE "." "/" dest "${pkg}")
  get_filename_component(srcdir "${pyx}" DIRECTORY)
  set(c_file "${CMAKE_CURRENT_BINARY_DIR}/${target}/${name}.c")
  add_custom_command(OUTPUT "${c_file}"
    COMMAND "${Python_EXECUTABLE}" -m cython -3 --module-name "${dotted}" "${CMAKE_CURRENT_SOURCE_DIR}/${pyx}" -o "${c_file}"
    DEPENDS "${pyx}" VERBATIM)
  Python_add_library(${target} MODULE WITH_SOABI "${c_file}" ${ARGN})
  set_target_properties(${target} PROPERTIES OUTPUT_NAME "${name}")
  target_include_directories(${target} PRIVATE "${srcdir}" pyemma/thermo/extensions/util)
  target_link_libraries(${target} PRIVATE Python::NumPy)
  if(UNIX)
    target_link_libraries(${target} PRIVATE m)
  endif()
  install(TARGETS ${target} DESTINATION "${dest}")
endfunction()

cython_module(pyemma._ext.variational.solvers.eig_qr.eig_qr pyemma/_ext/variational/solvers/eig_qr/eig_qr.pyx)
cython_module(pyemma._ext.orderedset._orderedset pyemma/_ext/orderedset/_orderedset.pyx)

set(T pyemma/thermo/extensions)
foreach(m bar wham mbar tram dtram mbar_direct tram_direct)
  cython_module(pyemma.thermo.extensions.${m} ${T}/${m}/${m}.pyx ${T}/${m}/_${m}.c ${T}/util/_util.c)
endforeach()
cython_module(pyemma.thermo.extensions.trammbar ${T}/trammbar/trammbar.pyx ${T}/tram/_tram.c ${T}/util/_util.c)
cython_module(pyemma.thermo.extensions.trammbar_direct ${T}/trammbar_direct/trammbar_direct.pyx ${T}/tram_direct/_tram_direct.c ${T}/util/_util.c)
target_compile_definitions(pyemma_thermo_extensions_trammbar PRIVATE TRAMMBAR)
target_compile_definitions(pyemma_thermo_extensions_trammbar_direct PRIVATE TRAMMBAR)
cython_module(pyemma.thermo.extensions.util ${T}/util/util.pyx ${T}/util/_util.c)
