# Browser player

The player runs the v0.2.0 cartridge in WebAssembly using the public Geolith libretro API. The supplied AES boot shim comes from the cartridge build. The cartridge is stored in three consecutive gzip streams so it can be served from GitHub Pages. The game is silent.

Geolith source revision: b165a0dfbfcb3b048f6da3f61cbeab2cc57f9a43. See the [upstream source](https://github.com/libretro/geolith-libretro/tree/b165a0dfbfcb3b048f6da3f61cbeab2cc57f9a43) and [license](Geolith-LICENSE.txt).

To rebuild the emulator, check out that revision of Geolith separately and invoke bash web/build.sh /absolute/path/to/geolith-libretro using Emscripten 4.0.10. Serve the repository root over HTTP and visit play.html.

The concatenated, decompressed Arc cartridge has SHA-256 `37bcc70db7d9aadae75a7d88873585f05ddc3afe70f620dc96511b474165f6e9`.
