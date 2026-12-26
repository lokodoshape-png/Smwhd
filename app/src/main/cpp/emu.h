// SMWHD - ponte com o nucleo Snes9x (API libretro).
#pragma once
#include "hd_renderer.h"
#include <string>
namespace emu {
extern void (*onAudio)(const int16_t* stereo, size_t frames);
extern uint16_t pad[2];               // bit = RETRO_DEVICE_ID_JOYPAD_*
bool load(const std::string& romPath, const std::string& saveDir);
void unload();
void reset();
void runFrame();
const RawFrame& frame();              // valido ate o proximo runFrame()
double fps();
double sampleRate();
bool saveState(const std::string& path);
bool loadState(const std::string& path);
bool loadSram(const std::string& path);
bool saveSram(const std::string& path); // so grava quando houve mudanca
bool readFile(const std::string& path, std::vector<uint8_t>& out);
bool writeFile(const std::string& path, const void* data, size_t size); // troca atomica
void forceSram(const std::string& path);
}
