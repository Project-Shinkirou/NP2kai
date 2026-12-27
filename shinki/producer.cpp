#ifndef SHINKI_VERSION
#define SHINKI_VERSION "0.1.0-local.native"
#endif
#include "bridge.hpp"
#include <shinki_emu.h>
static_assert(ShinkiEmuCORE_LAYOUT == 0x53484b4900040002ULL, "CoreKit v4 layout 2 required");
#include <algorithm>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <map>
#include <sstream>
#include <vector>
namespace fs = std::filesystem;
extern "C" {
extern unsigned hf_enable;
void hook_fontrom_setoutput(void (*)(const char *));
void hook_fontrom_flush();
}
static bool media(const RetroMedia &image, RetroGame *game) {
  auto ext = fs::u8path(image.name).extension().u8string();
  std::transform(ext.begin(), ext.end(), ext.begin(),
                 [](unsigned char c) { return std::tolower(c); });
  unsigned char header[32];
  if (image.length < 688 || !image.read(0, header, sizeof(header))) return false;
  auto word = [&](int i) -> uint64_t {
    return uint64_t(header[i]) | uint64_t(header[i+1]) << 8 |
           uint64_t(header[i+2]) << 16 | uint64_t(header[i+3]) << 24;
  };
  const bool disk =
      (ext == ".d88" && word(28) == image.length &&
       (header[27] == 0 || header[27] == 0x10 || header[27] == 0x20)) ||
      (ext == ".nhd" && !std::memcmp(header, "T98HDDIMAGE.R0", 14)) ||
      ((ext == ".hdi" || ext == ".fdi") && word(8) >= 32 &&
       word(8) + word(12) == image.length &&
       (word(16) == 256 || word(16) == 512 || word(16) == 1024)) ||
      (ext == ".hdm" && image.length == 1261568 &&
       (header[0] == 0xeb || header[0] == 0xe9));
  if (!disk || !game) return disk;
  const auto system = fs::u8path(game->save) / "system";
  if (fs::is_symlink(system) || fs::is_symlink(system / "np2kai")) return false;
  fs::create_directories(system / "np2kai");
  game->system = system.u8string();
  return true;
}

static bool directory(RetroTree &tree, RetroGame *game) {
  RetroMedia command;
  std::vector<RetroMedia> disks;
  if (tree.find("np2kai.cmd", command)) {
    if (command.directory || command.length == 0 || command.length > 16384) return false;
    std::string text(command.length, '\0');
    if (!command.read(0, text.data(), text.size())) return false;
    std::istringstream list(text);
    std::string token;
    if (!(list >> token) || token != "np2kai") return false;
    while (list >> std::ws && !list.eof()) {
      RetroMedia file;
      if (!(list >> std::quoted(token)) || disks.size() == 50 ||
          !tree.find(token, file) || file.directory || !media(file, nullptr)) return false;
      disks.push_back(file);
    }
  } else {
    RetroTree::Entries rows;
    if (!tree.list("", rows)) return false;
    for (auto &file : rows) {
      if (file.directory || !media(file, nullptr)) continue;
      if (!disks.empty()) return false;
      disks.push_back(file);
    }
  }
  if (disks.empty()) return false;
  // Only expose validated boot arguments. Host paths from the manifest are
  // never passed to the emulator. The command exists only in memory.
  std::string args = "np2kai";
  for (size_t i = 0; i < disks.size(); ++i) {
    auto &disk = disks[i];
    auto name = "d" + std::to_string(i) + RetroTree::fold(disk.name.substr(disk.name.rfind('.')));
    tree.aliases.emplace(name, disk);
    tree.writable.insert(disk.name);
    args += " \"" + std::string(RetroTree::prefix) + name + "\"";
    if (args.size() > 1000) return false;
    if (disks.size() == 1) tree.launch = name;
  }
  if (disks.size() > 1) {
    tree.launch = "launch.cmd";
    RetroMedia script;
    script.name = tree.launch;
    script.generated = std::make_shared<const std::string>(args + "\n");
    script.length = script.generated->size();
    tree.aliases.emplace(script.name, script);
  }
  RetroMedia bios;
  if (tree.find("np2kai", bios) && bios.directory) {
    RetroTree::Entries files;
    if (!tree.list(bios.name, files)) return false;
    for (const auto &file : files) {
      auto key = RetroTree::fold(file.name);
      if (!file.directory && key != "np2kai/np2kai.cfg")
        tree.systemFiles.emplace(key, file);
    }
  }
  return !game || media(disks.front(), game);
}

static bool resolve(const std::string &path, RetroGame *g, bool open) {
  try {
    auto root = fs::u8path(path);
    std::vector<fs::path> files;
    const bool single = fs::is_regular_file(root);
    auto collect = [&](const fs::directory_entry &entry) {
      auto ext = entry.path().extension().string();
      std::transform(ext.begin(), ext.end(), ext.begin(),
                     [](unsigned char c) { return std::tolower(c); });
      if (!entry.is_regular_file() || entry.is_symlink() ||
          entry.file_size() < 688)
        return;
      if (ext == ".d88" || ext == ".hdi" || ext == ".hdm" || ext == ".fdi" ||
          ext == ".nhd")
        files.push_back(entry.path());
    };
    if (single) {
      collect(fs::directory_entry(root));
      root = root.parent_path();
    } else {
      for (const auto &entry : fs::directory_iterator(root))
        collect(entry);
    }
    if (files.empty())
      return false;
    if (!open)
      return true;
    std::sort(files.begin(), files.end());
    // An optional launch list selects the exact set and boot order.
    auto list = root / "np2kai.cmd";
    if (!single && fs::is_regular_file(list) && !fs::is_symlink(list)) {
      std::ifstream in(list);
      std::string command, name;
      in >> command;
      if (command != "np2kai")
        return false;
      std::vector<fs::path> selected;
      while (in >> std::quoted(name)) {
        auto candidate = root / fs::u8path(name);
        if (std::find(files.begin(), files.end(), candidate) == files.end())
          return false;
        selected.push_back(candidate);
      }
      if (selected.empty() || !in.eof())
        return false;
      files.swap(selected);
    }
    auto save = root / ".shinki" / "np2kai";
    for (auto &dir :
         std::vector<fs::path>{root / ".shinki", save, save / "system",
                               save / "system" / "np2kai"})
      if (fs::is_symlink(dir))
        return false;
    fs::create_directories(save / "system" / "np2kai");
    auto bios = root / "np2kai";
    if (fs::is_directory(bios))
      for (auto &e : fs::directory_iterator(bios))
        if (e.is_regular_file() && !e.is_symlink())
          fs::copy_file(e.path(),
                        save / "system" / "np2kai" / e.path().filename(),
                        fs::copy_options::skip_existing);
    g->system = (save / "system").u8string();
    g->save = save.u8string();
    std::string cmd = "np2kai";
    for (auto &p : files) {
      auto copy = save / p.filename();
      if (fs::is_symlink(copy) || copy.u8string().size() > 220 ||
          p.filename().string().find('"') != std::string::npos)
        return false;
      fs::copy_file(p, copy, fs::copy_options::skip_existing);
      cmd += " \"" + p.filename().u8string() + "\"";
    }
    if (files.size() == 1)
      g->content = (save / files.front().filename()).u8string();
    else {
      if (cmd.size() > 1000 || files.size() > 50)
        return false;
      g->content = (save / "launch.cmd").u8string();
      std::ofstream out(g->content);
      out << cmd << "\n";
      if (!out)
        return false;
    }
    return true;
  } catch (...) {
    return false;
  }
}

// A text row is redrawn as the typewriter advances. Keep its latest revision.
// CG-ROM reads outside the text renderer have no coordinates.

static std::map<int, std::string> rows, visible, changed;
static int currentRow = -1;
static unsigned quiet = 0;
static std::string rawText, previous;
static void (*emitLine)(const char *);
extern "C" void shinki_row(int y) {
  currentRow = y;
  if (y >= 0)
    rows[y].clear();
}
static void capture(const char *raw) {
  auto &line = currentRow < 0 ? rawText : rows[currentRow];
  if (line.size() + strlen(raw) < 4096)
    line += raw;
}
static void installHook(void (*sink)(const char *)) {
  hf_enable = sink != nullptr;
  emitLine = sink;
  rows.clear();
  visible.clear();
  changed.clear();
  currentRow = -1;
  quiet = 0;
  rawText.clear();
  previous.clear();
  hook_fontrom_setoutput(sink ? capture : nullptr);
}
static void flushRows() {
  hook_fontrom_flush();
  if (!emitLine)
    return;
  if (quiet < 10)
    ++quiet;
  if (rows.empty()) {
    if (!rawText.empty())
      emitLine(rawText.c_str());
    rawText.clear();
    return;
  }
  rawText.clear();
  bool dirty = false;
  for (auto &[y, line] : rows) {
    auto end = line.find_last_not_of(" ");
    line.resize(end == std::string::npos ? 0 : end + 1);
    if (visible[y] == line)
      continue;
    visible[y] = line;
    if (quiet >= 10)
      changed.clear();
    quiet = 0;
    dirty = true;
    if (line.empty())
      changed.erase(y);
    else
      changed[y] = line;
  }
  rows.clear();
  if (!dirty)
    return;
  std::string block, preceding;
  for (auto &[y, line] : changed) {
    if (line == preceding) continue;
    preceding = line;
    // A scrolling text plane can expose the tail of the preceding scanline.
    size_t overlap = std::min(block.size(), line.size());
    while (overlap >= 9 && block.compare(block.size() - overlap, overlap, line,
                                         0, overlap) != 0)
      --overlap;
    if (overlap < 9)
      overlap = 0;
    if (overlap == line.size())
      continue;
    if (!block.empty() && !overlap)
      block += '\n';
    block += line.substr(overlap);
  }
  if (block != previous) {
    shinki_retro_redraw(block);
    previous = block;
  }
}
const RetroProducer producer = {"pc98",      "NP2kai",    "Neko Project II kai",
                                "NEC PC-98", "pc98-disk", resolve,
                                installHook, flushRows, SHINKI_VERSION, nullptr, true, media, true, directory};
