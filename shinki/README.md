# NP2kai for ShinkiEMU

本地实验版基于 AZO234/NP2kai 5939e0c6d5985c4c08fc70f289a83290e5d3e6f7。Windows 包使用 CoreKit 86b061971e5cd4e6a249e9d159ab939128d3d086，需支持 PC-98 的 ABI v4 Manager。请将 NP2kai、CoreKit 和 ShinkiEMU 三个仓库放在同一目录中。

## 构建

使用 Python 3、GNU Make、MinGW-w64 和已激活的 Emscripten SDK。在 NP2kai 根目录执行以下命令。

```powershell
python shinki/build.py windows
python shinki/build.py web
Set-Location ../ShinkiEMU
python Platforms/Web/web.py build --producer ../NP2kai/shinki/web.json --base-url http://127.0.0.1:8104
python Platforms/Web/web.py serve --port 8104
```

Manager Web 的 Rust 和 wasm-bindgen 依赖见其 Platforms/Web/README.md。Windows 本地包位于 shinki/out/np2kai-windows.zip。仅用实验版 ABI v4 Manager 导入。核心不附带游戏、BIOS 或字体 ROM。

## 使用

每款游戏使用独立目录。把 D88、HDM、FDI、HDI 或 NHD 文件放在顶层，用户提供的 BIOS、FONT.ROM 或 font.bmp 放在其下的 np2kai 文件夹。Web 也能在设置里单独选择 BIOS 文件夹。浏览器本地预览从 Web • Experimental 核心源安装。

默认按文件名顺序挂载。多盘可添加 UTF-8 文件 np2kai.cmd，示例为 `np2kai "Disk A.d88" "Disk B.d88" "Disk C.d88"`。只允许引用当前目录发现的镜像。长路径或过长清单需先缩短副本文件名。Web 的启动盘选择会覆盖默认顺序。Windows 通过会话菜单操作，Web 通过 F5 快存、F6 快读、F7 上一盘、F8 下一盘、F9 复位。游戏内操作可用 Enter、空格、方向键及鼠标。

磁盘副本和快速状态使用游戏目录下的 .shinki/np2kai。初次使用会复制完整镜像，需预留空间。不要用同一路径替换不同版本的原盘。浏览器请用退出按钮完成同步。当前浏览器存储对单个既有用户文件限制为 64 MiB。

## 字幕

文字层按行坐标覆盖旧内容，稳定十帧后才触发翻译。CG-ROM 取字使用文本流。自带点阵字库和图片文字可能没有输出。Windows 和 Web 的字幕以半透明浮窗覆盖游戏，默认在底部居中。按住把手或文字拖动，双击恢复默认位置。位置在当前会话内保留，窗口缩放或切换全屏时自动适应。

在 **设置 → 字幕** 中选择显示模式、字体、字号（12–50 px）、字重、斜体、文字颜色和背景不透明度。页面顶部的示例随设置变化。Noto Sans SC 和 JP 随应用提供，宋体和楷体取决于系统是否安装对应字体。用「恢复默认样式」重置。Windows 和浏览器各自保存设置。

桌面右下角 CC 的模式、字号和颜色与全局设置同步。Web 的游戏设置默认使用全局字幕样式。已有单游戏字号、颜色或字体文件的条目可勾选「使用全局字幕样式」切回全局，也可取消勾选并指定单游戏字体文件、模式、字号和颜色。翻译由 Manager 翻译配置提供。Web 游戏设置可上传字体和 UTF-8 JSON 字典，如 `{"こんにちは":"你好"}`。在线选项仅用于用户指定的 Chat Completions 端点，需允许浏览器跨域请求。密钥只在本次启动使用。

## 验证

用 NASM 和 python shinki/test_disk.py DIRECTORY 创建一次性测试盘。将 BIOS 副本放入 DIRECTORY/np2kai 后，运行 python shinki/check_web.py DIRECTORY --channel chrome 或使用 msedge。测试拦截本地翻译地址，断言渐进字幕没有重复前缀，只产生一项稳定的测试短句请求。

上游改动集中在 libretro 构建、参数和设备释放、文件打开、字体编码与 40/80 列文字行观测。通用 ABI、帧和输入代码在 CoreKit。样本验证见 docs/coverage/np2kai.md。
After packaging the Windows DLL, run python shinki/release.py to create the Windows archive and validate the fork identity, descriptor, licenses and file hashes using CoreKit 86b061971e5cd4e6a249e9d159ab939128d3d086.


## Windows caption development branch

Use CoreKit acd48972f2def8bcfbc79061572acce147c0953e for this branch. The earlier release instructions document the published package. Recompile the bridge and producer together. Caption v2 sends a replaceable draft followed by a stable JSON view for host translation. Hosts advertising v1 alone receive UTF-8 captions. Translation is overlay-only.

PC-98 text comes from the font ROM and text-plane redraw callbacks. Boot memory counters are suppressed and adjacent rows differing only in indentation are coalesced. The adapter can still expose menus and BASIC prompts. Bitmap-only lettering has no text-plane representation.


## Cross-platform development

Use the matching CoreKit libretro-platforms development branch. The bridge
uses the host audio service and shared Rust PCM converter and encoding
services. For Linux, Android, OpenHarmony and Apple SDK targets, run
python shinki/native_build.py <Rust target> with the appropriate SDK.
Windows continues to use the native Windows recipe. The local development
package is not a reviewed release identity.
