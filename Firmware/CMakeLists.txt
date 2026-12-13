
# The following lines of boilerplate have to be in your project's CMakeLists
# in this exact order for cmake to work correctly
cmake_minimum_required(VERSION 3.16)


include($ENV{IDF_PATH}/tools/cmake/project.cmake)

# This firmware supports the ESP32-S3 only (the code for the classic ESP32 has been removed).
if(NOT "${IDF_TARGET}" STREQUAL "esp32s3")
  message(FATAL_ERROR "OVMS: unsupported target '${IDF_TARGET}', set IDF_TARGET=esp32s3")
endif()

project(ovms3)
