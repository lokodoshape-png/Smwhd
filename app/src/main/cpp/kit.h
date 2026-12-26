// Extrai os graficos da ROM do usuario para PNG, remonta com as edicoes e cria patches BPS.
#pragma once
#include <string>
// Todas devolvem "" se deu certo, ou a explicacao do problema.
std::string kitExtract(const std::string& rom, const std::string& dir);
std::string kitBuild(const std::string& rom, const std::string& dir, const std::string& outBps, const std::string& outRom, std::string& report);
std::string kitCreateBps(const std::string& original, const std::string& modified, const std::string& outBps);
