# Pyswisseph CMakeLists.txt
#
# Builds the swisseph extension module against the Python stable ABI (abi3).
# Used through scikit-build-core when building wheels (see pyproject.toml),
# and usable directly with cmake.

cmake_minimum_required( VERSION 3.26...4.0 )

project( pyswisseph LANGUAGES C CXX )

message( STATUS "-- Configuring pyswisseph..." )

if ( NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES )
    set( CMAKE_BUILD_TYPE Release )
endif()

# The static libraries below end up in a shared module
set( CMAKE_POSITION_INDEPENDENT_CODE ON )

# MinGW variable
if ( WIN32 AND NOT MSVC )
    set( MINGW ON )
else()
    set( MINGW OFF )
endif()

# Python version
# The stable ABI used by pyswisseph.c requires Python 3.10 or later.
set( PYSWE_MINIMUM_PYTHON_VERSION
    3.10
    CACHE STRING "Minimum Python version" )

# Options
option( PYSWE_AUTO_SET_EPHE_PATH
    "Automaticaly set ephemeris path on module import"
    ON )
option( PYSWE_USE_SWEPHELP
    "Build extra functions"
    ON )
option( PYSWE_BUNDLED_LIBS
    "Always use the bundled libswe and sqlite3, never those of the system"
    OFF )

# Under scikit-build-core, everything installed ends up in the wheel
if ( SKBUILD )
    set( PYSWE_INSTALL_LIBS_DEFAULT OFF )
    set( PYSWE_INSTALL_DIR_DEFAULT . )
else()
    set( PYSWE_INSTALL_LIBS_DEFAULT ON )
    set( PYSWE_INSTALL_DIR_DEFAULT "" )
endif()
option( PYSWE_INSTALL_LIBS
    "Also install the bundled static libraries and their headers"
    ${PYSWE_INSTALL_LIBS_DEFAULT} )
set( PYSWE_INSTALL_DIR
    "${PYSWE_INSTALL_DIR_DEFAULT}"
    CACHE STRING "Where to install the module (default: Python site-packages)" )

# Default ephemeris path
# Leave empty to use the platform default defined in pyswisseph.c
set( PYSWE_DEFAULT_EPHE_PATH
    ""
    CACHE STRING "Default ephemeris search path" )

# Find Python
find_package( Python ${PYSWE_MINIMUM_PYTHON_VERSION} REQUIRED
    COMPONENTS Interpreter Development.Module Development.SABIModule )
message( STATUS "... Using Python version ${Python_VERSION}" )

# Find a system libswe (same version as the bundled one)
set( PYSWE_LIBSWE_VERSION 2.10.3 )
if ( NOT PYSWE_BUNDLED_LIBS )
    find_package( PkgConfig QUIET )
    if ( PkgConfig_FOUND )
        pkg_check_modules( PYSWE_SYSTEM_SWE QUIET IMPORTED_TARGET
            swe=${PYSWE_LIBSWE_VERSION} )
    endif()
endif()

if ( PYSWE_INSTALL_LIBS )
    set( PYSWE_SUBDIRECTORY_ARGS "" )
else()
    set( PYSWE_SUBDIRECTORY_ARGS EXCLUDE_FROM_ALL )
endif()

# Configure cswisseph
if ( PYSWE_SYSTEM_SWE_FOUND )
    message( STATUS "... Using system libswe ${PYSWE_SYSTEM_SWE_VERSION}" )
    if ( PYSWE_SYSTEM_SWE_INCLUDE_DIRS )
        set( LIBSWE_INCLUDE_PATH ${PYSWE_SYSTEM_SWE_INCLUDE_DIRS}
            CACHE STRING "Path to swisseph header files" )
    endif()
    if ( NOT PYSWE_DEFAULT_EPHE_PATH )
        set( PYSWE_DEFAULT_EPHE_PATH
            "/usr/share/libswe/ephe:/usr/local/share/libswe/ephe" )
    endif()
else()
    message( STATUS "... Using internal libswe" )
    add_subdirectory( libswe ${PYSWE_SUBDIRECTORY_ARGS} )
endif()

# Configure swephelp
if ( PYSWE_USE_SWEPHELP )
    if ( PYSWE_BUNDLED_LIBS )
        # swephelp looks for sqlite3 with pkg-config: make it find nothing
        set( ENV{PKG_CONFIG_LIBDIR} "${CMAKE_CURRENT_BINARY_DIR}/no-pkgconfig" )
        set( ENV{PKG_CONFIG_PATH} "" )
    endif()
    add_subdirectory( swephelp ${PYSWE_SUBDIRECTORY_ARGS} )
    if ( TARGET sqlite3 )
        # swephelp opens its databases with "file:" URIs
        target_compile_definitions( sqlite3 PRIVATE SQLITE_USE_URI=1 )
    endif()
endif()

# Target
python_add_library( swisseph MODULE WITH_SOABI USE_SABI 3.10 pyswisseph.c )

set_target_properties( swisseph PROPERTIES
    C_STANDARD 99
    C_EXTENSIONS ON )

# Defines
if ( MSVC )
    target_compile_definitions( swisseph PRIVATE _CRT_SECURE_NO_WARNINGS )
else()
    target_compile_options( swisseph PRIVATE -Wall )
endif()

if ( PYSWE_DEFAULT_EPHE_PATH )
    target_compile_definitions( swisseph PRIVATE
        PYSWE_DEFAULT_EPHE_PATH="${PYSWE_DEFAULT_EPHE_PATH}" )
endif()

if ( PYSWE_AUTO_SET_EPHE_PATH )
    target_compile_definitions( swisseph PRIVATE PYSWE_AUTO_SET_EPHE_PATH=1 )
    message( STATUS "... Ephemeris path will be set on module import..." )
else()
    target_compile_definitions( swisseph PRIVATE PYSWE_AUTO_SET_EPHE_PATH=0 )
endif()

if ( PYSWE_USE_SWEPHELP )
    target_compile_definitions( swisseph PRIVATE PYSWE_USE_SWEPHELP=1 )
    message( STATUS "... Extra functions will be compiled..." )
else()
    target_compile_definitions( swisseph PRIVATE PYSWE_USE_SWEPHELP=0 )
endif()

# Includes and linkage
if ( PYSWE_USE_SWEPHELP )
    target_include_directories( swisseph PRIVATE swephelp )
    target_link_libraries( swisseph PRIVATE swephelp )
    if ( TARGET sqlite3 )
        target_link_libraries( swisseph PRIVATE sqlite3 )
    else()
        # system sqlite3, as found by swephelp
        target_include_directories( swisseph PRIVATE ${SQLITE3_INCLUDE_DIRS} )
        target_link_libraries( swisseph PRIVATE ${SQLITE3_LDFLAGS} )
    endif()
endif()

if ( PYSWE_SYSTEM_SWE_FOUND )
    target_link_libraries( swisseph PRIVATE PkgConfig::PYSWE_SYSTEM_SWE )
else()
    target_include_directories( swisseph PRIVATE libswe )
    target_link_libraries( swisseph PRIVATE swe )
endif()

if ( NOT MSVC )
    target_link_libraries( swisseph PRIVATE m ${CMAKE_DL_LIBS} )
endif()

# Installation
if ( NOT PYSWE_INSTALL_DIR )
    set( PYSWE_INSTALL_DIR "${Python_SITEARCH}" )
endif()
install( TARGETS swisseph LIBRARY DESTINATION "${PYSWE_INSTALL_DIR}" )

# vi: set fenc=utf-8 ff=unix et sw=4 ts=4 sts=4 :
