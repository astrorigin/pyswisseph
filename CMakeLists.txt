# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

cmake_minimum_required(VERSION 3.18)

project(swisseph LANGUAGES C)

find_package(Python3 3.10 REQUIRED COMPONENTS Interpreter Development.Module)

enable_testing()

add_subdirectory(libswe EXCLUDE_FROM_ALL)

set(swisseph_pythonpath "${CMAKE_CURRENT_BINARY_DIR}")
if(CMAKE_CONFIGURATION_TYPES)
    set(swisseph_pythonpath "${swisseph_pythonpath}/$<CONFIG>")
endif()
set(swisseph_package_dir "${swisseph_pythonpath}/swisseph")

foreach(package_file IN ITEMS __init__.py _validation.py capi.pyi constants.py legacy.py py.typed)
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

add_test(
    NAME python-tests
    COMMAND "${Python3_EXECUTABLE}" -m unittest discover
        -s "${CMAKE_CURRENT_SOURCE_DIR}/tests"
        -v
)
set_tests_properties(python-tests PROPERTIES
    ENVIRONMENT "PYTHONPATH=${swisseph_pythonpath}"
)
