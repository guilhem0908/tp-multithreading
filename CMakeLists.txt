cmake_minimum_required(VERSION 3.24)
project(low_level LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
set(BUILD_TESTING OFF CACHE BOOL "" FORCE)
set(CPR_ENABLE_SSL OFF CACHE BOOL "" FORCE)
set(CPR_CURL_USE_LIBPSL OFF CACHE BOOL "" FORCE)
set(CURL_ZLIB OFF CACHE BOOL "" FORCE)
set(CPR_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(EIGEN_BUILD_DOC OFF CACHE BOOL "" FORCE)
set(EIGEN_BUILD_PKGCONFIG OFF CACHE BOOL "" FORCE)

include(FetchContent)
FetchContent_Declare(
  json
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  URL "https://github.com/nlohmann/json/releases/download/v3.12.0/json.tar.xz")
FetchContent_Declare(
  cpr
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  URL "https://github.com/libcpr/cpr/archive/refs/tags/1.15.1.tar.gz")
FetchContent_Declare(
  eigen
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  URL "https://gitlab.com/libeigen/eigen/-/archive/3.4.1/eigen-3.4.1.tar.gz")
FetchContent_MakeAvailable(json cpr eigen)

find_package(OpenMP COMPONENTS CXX)

add_executable(low_level src/low_level.cpp)
target_link_libraries(low_level PRIVATE nlohmann_json::nlohmann_json cpr::cpr
                                        Eigen3::Eigen)
if(OpenMP_CXX_FOUND)
  target_link_libraries(low_level PRIVATE OpenMP::OpenMP_CXX)
endif()
