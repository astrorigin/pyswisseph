# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

cmake_minimum_required(VERSION 3.18)

project(swisseph LANGUAGES C)

if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/libswe/CMakeLists.txt")
    message(FATAL_ERROR
        "The libswe submodule is missing. Clone the repository with "
        "--recurse-submodules, run 'git submodule update --init', or "
        "build from the source distribution.")
endif()

if(NOT CMAKE_CONFIGURATION_TYPES AND NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

find_package(Python3 3.10 REQUIRED COMPONENTS Interpreter Development.Module)

enable_testing()

# libswe is linked statically into the extension module. Hide its symbols
# so that only the module's initialization function is exported.
set(CMAKE_C_VISIBILITY_PRESET hidden)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

add_subdirectory(libswe EXCLUDE_FROM_ALL)

# Default ephemeris search path, compiled into libswe as SE_EPHE_PATH and
# exposed as the SE_EPHE_PATH constant. Empty keeps the libswe default.
if(WIN32)
    set(swisseph_default_ephe_path "")
else()
    set(swisseph_default_ephe_path
        "/usr/share/libswe/ephe:/usr/local/share/libswe/ephe:/usr/share/swisseph:/usr/local/share/swisseph")
endif()
set(SWISSEPH_EPHE_PATH "${swisseph_default_ephe_path}" CACHE STRING
    "Default ephemeris search path (empty: libswe default)")
if(NOT SWISSEPH_EPHE_PATH STREQUAL "")
    # libswe copies the path into a 256-byte buffer and appends up to 13
    # bytes (sweph.c, swe_set_ephe_path).
    string(LENGTH "${SWISSEPH_EPHE_PATH}" swisseph_ephe_path_length)
    if(swisseph_ephe_path_length GREATER 242)
        message(FATAL_ERROR "SWISSEPH_EPHE_PATH must not exceed 242 bytes")
    endif()
    if(SWISSEPH_EPHE_PATH MATCHES "\"")
        message(FATAL_ERROR "SWISSEPH_EPHE_PATH must not contain quotes")
    endif()
    string(REPLACE "\\" "\\\\" swisseph_ephe_path "${SWISSEPH_EPHE_PATH}")
    string(REPLACE ";" "\\;" swisseph_ephe_path "${swisseph_ephe_path}")
    target_compile_definitions(swe PUBLIC
        "SE_EPHE_PATH=\"${swisseph_ephe_path}\"")
endif()

set(swisseph_pythonpath "${CMAKE_CURRENT_BINARY_DIR}")
if(CMAKE_CONFIGURATION_TYPES)
    set(swisseph_pythonpath "${swisseph_pythonpath}/$<CONFIG>")
endif()
set(swisseph_package_dir "${swisseph_pythonpath}/swisseph")

foreach(package_file IN ITEMS
    __init__.py _angles.py _crossings.py _eclipses.py _errors.py _heliacal.py
    _horizon.py _houses.py _positions.py _settings.py _time.py _validation.py
    capi.pyi constants.py constants.pyi py.typed types.py
    legacy/__init__.py legacy/_angles.py legacy/_constants.py
    legacy/_crossings.py legacy/_eclipses.py legacy/_errors.py
    legacy/_heliacal.py legacy/_horizon.py legacy/_houses.py
    legacy/_positions.py legacy/_sequences.py legacy/_settings.py
    legacy/_time.py)
    file(GENERATE
        OUTPUT "${swisseph_package_dir}/${package_file}"
        INPUT "${CMAKE_CURRENT_SOURCE_DIR}/src/swisseph/${package_file}"
    )
endforeach()

Python3_add_library(capi MODULE WITH_SOABI
    src/swisseph/capi.c
)

target_link_libraries(capi PRIVATE swe)
target_include_directories(capi PRIVATE libswe)

if(UNIX)
    target_link_libraries(capi PRIVATE m)
endif()

set_target_properties(capi PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${swisseph_package_dir}"
    RUNTIME_OUTPUT_DIRECTORY "${swisseph_package_dir}"
)

# Wheels take the Python files from src/swisseph (pyproject.toml) and the
# extension module from this rule.
install(TARGETS capi LIBRARY DESTINATION swisseph)

add_test(
    NAME python-tests
    COMMAND "${Python3_EXECUTABLE}" -m unittest discover
        -s "${CMAKE_CURRENT_SOURCE_DIR}/tests"
        -v
)
# The tests compare the built-in ephemeris path with the configured value.
string(REPLACE ";" "\\;" swisseph_test_ephe_path "${SWISSEPH_EPHE_PATH}")
set_tests_properties(python-tests PROPERTIES
    ENVIRONMENT
        "PYTHONPATH=${swisseph_pythonpath};SWISSEPH_EPHE_PATH=${swisseph_test_ephe_path}"
)

# The source distribution excludes libswe/doc.
if(IS_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/libswe/doc")
    add_test(
        NAME manual-sources
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tools/libswe_docs.py" sync
    )
endif()

option(SWISSEPH_TEST_UPSTREAM "Run safe upstream bug characterization" OFF)
if(SWISSEPH_TEST_UPSTREAM)
    add_test(
        NAME upstream-characterization
        COMMAND "${Python3_EXECUTABLE}" -m unittest discover
            -s "${CMAKE_CURRENT_SOURCE_DIR}/tests/upstream"
            -v
    )
    set_tests_properties(upstream-characterization PROPERTIES
        ENVIRONMENT "PYTHONPATH=${swisseph_pythonpath}"
        TIMEOUT 60
    )
endif()
