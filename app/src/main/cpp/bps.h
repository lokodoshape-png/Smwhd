// Aplicador de patches BPS (formato aberto, de byuu).
#pragma once
#include <cstdint>
#include <string>
#include <vector>
// Devolve "" se deu certo, ou a explicacao do problema. Confere os tres CRC32 do arquivo.
std::string bpsApply(std::vector<uint8_t> source, const std::vector<uint8_t>& patch, std::vector<uint8_t>& out);
uint32_t crc32Of(const uint8_t* data, size_t size);
std::string bpsApplyFile(const std::string& source, const std::string& patch, const std::string& out);
