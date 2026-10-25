cmake_minimum_required(VERSION 3.20)
project(GrandTheftArgonNative CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Source files
set(ENGINE_SOURCES
    src/main.cpp
    src/save_system.cpp
    src/world_proc_gen.cpp
    src/world_system.cpp
    src/vehicle_system.cpp
    src/mission_system.cpp
    src/combat_system.cpp
    src/economy_system.cpp
    src/audio_vfx_system.cpp
    src/ui_system.cpp
    src/camera_system.cpp
)

include_directories(include)

# Find Raylib
find_package(raylib 5.0 QUIET)
if (NOT raylib_FOUND)
    # Fetch Raylib automatically if not installed locally
    include(FetchContent)
    FetchContent_Declare(
        raylib
        GIT_REPOSITORY https://github.com/raysan5/raylib.git
        GIT_TAG 5.0
    )
    FetchContent_MakeAvailable(raylib)
endif()

add_executable(${PROJECT_NAME} ${ENGINE_SOURCES})
target_link_libraries(${PROJECT_NAME} PRIVATE raylib)

# Compiler optimization flags
if (MSVC)
    target_compile_options(${PROJECT_NAME} PRIVATE /O2 /W4 /permissive-)
else()
    target_compile_options(${PROJECT_NAME} PRIVATE -O3 -Wall -Wextra -Wno-unused-parameter)
endif()
