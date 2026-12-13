set(srcs)
set(include_dirs)
set(priv_includedirs)

if (CONFIG_OVMS_SC_GPL_MONGOOSE)
  list(APPEND srcs "mongoose/mongoose.c" "src/mongoose_client.cpp")
  list(APPEND include_dirs "include" "mongoose" "src")

  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${srcs}" "mongoose/mongoose.h")

if (CONFIG_MG_SSL_IF_WOLFSSL)
  list(APPEND priv_includedirs "../wolfssl/wolfssl" "../wolfssl/wolfssl/wolfssl")
endif ()

set(MG_VERSION_COMPONENTS)
# Extract the version with CMake only (no cat/grep/cut/sed), so this also works on Windows hosts
set(MG_VERSION "0.0")
if (EXISTS "${COMPONENT_DIR}/mongoose/mongoose.h")
  file(STRINGS "${COMPONENT_DIR}/mongoose/mongoose.h" MG_VERSION_LINE REGEX "^#define MG_VERSION ")
  if (MG_VERSION_LINE MATCHES "\"([0-9.]+)\"")
    set(MG_VERSION "${CMAKE_MATCH_1}")
  endif ()
else ()
  message(FATAL_ERROR "mongoose: submodule sources missing in ${COMPONENT_DIR}/mongoose (run: git submodule update --init)")
endif ()
# include(CMakePrintHelpers)
# cmake_print_variables(MG_VERSION)
message(STATUS "Compiled Mongoose version: ${MG_VERSION}" )

string(REPLACE "." ";" MG_VERSION_COMPONENTS ${MG_VERSION})
# cmake_print_variables(MG_VERSION_COMPONENTS)

set(MG_VERSION_MAJOR 0)
set(MG_VERSION_MINOR 0)
set(MG_VERSION_PATCH 0)
list(LENGTH MG_VERSION_COMPONENTS MG_VERSION_COMPONENTS_LENGTH)
# cmake_print_variables(MG_VERSION_COMPONENTS_LENGTH)

if (MG_VERSION_COMPONENTS_LENGTH GREATER "0")
  list(POP_FRONT MG_VERSION_COMPONENTS MG_VERSION_MAJOR)
  if (MG_VERSION_COMPONENTS_LENGTH GREATER "1")
    list(POP_FRONT MG_VERSION_COMPONENTS MG_VERSION_MINOR)
    if (MG_VERSION_COMPONENTS_LENGTH GREATER "2")
      list(POP_FRONT MG_VERSION_COMPONENTS MG_VERSION_PATCH)
    endif ()
  endif ()
endif ()
# cmake_print_variables(MG_VERSION_MAJOR MG_VERSION_MINOR MG_VERSION_PATCH)

configure_file("${COMPONENT_DIR}/mg_version.h.in" "${COMPONENT_DIR}/include/mg_version.h" @ONLY)

endif ()

# requirements can't depend on config
idf_component_register(SRCS ${srcs}
                       INCLUDE_DIRS ${include_dirs}
                       REQUIRES "lwip" "mbedtls" "wolfssl"
                       PRIV_REQUIRES "main" "freertos"
                       PRIV_INCLUDE_DIRS ${priv_includedirs}
                       # WHOLE_ARCHIVE
                       )

if (CONFIG_OVMS_SC_GPL_MONGOOSE)

  # Only options that do not change the layout of the mongoose structures may be set here:
  # these definitions apply to this component only, while mongoose.h is included by many others.
  # Options that change a structure (MG_ENABLE_IPV6, MG_ENABLE_SSL, ...) belong in include/mg_locals.h.
  component_compile_definitions("MG_ARCH=MG_ARCH_FREERTOS" "MG_ENABLE_LINES=1" "MG_ENABLE_LWIP=1" "MG_ENABLE_ASSERT=1")

if (CONFIG_MG_SSL_IF_MBEDTLS)
  component_compile_definitions("MG_ENABLE_MBEDTLS=1")
endif ()

endif ()
