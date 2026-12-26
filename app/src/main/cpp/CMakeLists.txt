cmake_minimum_required(VERSION 3.18)
project(smwhd C CXX)
set(CMAKE_CXX_STANDARD 17)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
set(S ${CMAKE_CURRENT_SOURCE_DIR}/snes9x)
file(GLOB CORE ${S}/apu/apu.cpp ${S}/apu/bapu/dsp/sdsp.cpp ${S}/apu/bapu/smp/smp.cpp ${S}/apu/bapu/smp/smp_state.cpp
  ${S}/bsx.cpp ${S}/c4.cpp ${S}/c4emu.cpp ${S}/cheats.cpp ${S}/cheats2.cpp ${S}/clip.cpp ${S}/conffile.cpp ${S}/controls.cpp
  ${S}/cpu.cpp ${S}/cpuexec.cpp ${S}/cpuops.cpp ${S}/crosshairs.cpp ${S}/dma.cpp ${S}/dsp*.cpp ${S}/fxinst.cpp ${S}/fxemu.cpp
  ${S}/gfx.cpp ${S}/globals.cpp ${S}/memmap.cpp ${S}/obc1.cpp ${S}/msu1.cpp ${S}/ppu.cpp ${S}/stream.cpp ${S}/sa1.cpp ${S}/sa1cpu.cpp
  ${S}/screenshot.cpp ${S}/sdd1.cpp ${S}/sdd1emu.cpp ${S}/seta*.cpp ${S}/snapshot.cpp ${S}/snes9x.cpp ${S}/spc7110.cpp ${S}/srtc.cpp
  ${S}/tile.cpp ${S}/tileimpl-*.cpp ${S}/sha256.cpp ${S}/bml.cpp ${S}/movie.cpp ${S}/fscompat.cpp
  ${S}/libretro/libretro.cpp ${S}/filter/snes_ntsc.c ${S}/filter/xbrz.cpp)
add_library(core STATIC ${CORE} emu.cpp bps.cpp kit.cpp lodepng/lodepng.cpp hd_renderer.cpp)
target_include_directories(core PUBLIC ${S}/libretro ${S}/libretro/libretro-common/include ${S} ${S}/apu ${S}/apu/bapu)
target_compile_definitions(core PUBLIC __LIBRETRO__ HAVE_STRINGS_H HAVE_STDINT_H RIGHTSHIFT_IS_SAR)
target_compile_options(core PRIVATE -O3 -w -fPIC)
if(ANDROID)
  add_library(smwhd SHARED android_main.cpp)
  target_link_libraries(smwhd core aaudio GLESv2 log)
  target_link_options(smwhd PRIVATE -Wl,-z,max-page-size=16384)
elseif(NOT SMWHD_NO_HOSTCHECK)
  find_package(Threads REQUIRED)
  add_executable(hostcheck hostcheck.cpp)
  target_link_libraries(hostcheck core Threads::Threads)
  add_executable(kitcheck kitcheck.cpp)
  target_link_libraries(kitcheck core Threads::Threads)
  add_executable(bpscheck bpscheck.cpp)
  target_link_libraries(bpscheck core Threads::Threads)
endif()
