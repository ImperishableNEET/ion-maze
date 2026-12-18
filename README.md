# Ion Maze • Hoist 320

Ion Maze is an original Neo Geo raycaster by Player Two Start. Hoist draws 320 wall rays per view and uses 128 MiB of graphics ROM.

Download the [Hoist release](https://github.com/ImperishableNEET/ion-maze/releases/tag/v0.1.0) for the playable cartridge, Windows launcher and videos. Load IonMaze.neo in RetroArch with Geolith, or run Play Ion Maze.cmd with PowerShell 7 installed. RetroArch can be on PATH, at C:/RetroArch-Win64/retroarch.exe, or at the path set in IONMAZE_RETROARCH. The bundle includes a generated AES boot shim. The demo is silent.

| Action | Keyboard | Neo Geo |
| --- | --- | --- |
| Forward / backward | W / S or ↑ / ↓ | Up / Down |
| Turn | Q / R or ← / → | Left / Right |
| Strafe | A / D or hold C with ← / → | Hold C with Left / Right |
| Run | Hold Shift | Hold D |
| Fire | Hold left Ctrl | Hold A |
| Gate or lift | E or Space | B |
| Pause | Enter | Start |

Choose Resume or Restart with ↑ / ↓ or W / S, then press Enter or Fire. The extra keyboard inputs use the second controller port in the supplied RetroArch configuration. The original controller layout works on port one. Use Esc to exit RetroArch.

The textured floors and ceilings, carbine, suit and animated drones are cartridge features. Open play.html for the older browser approximation. Click the view to capture the mouse, move horizontally to aim, then left-click to fire. Esc releases the mouse. The preview has its own JavaScript renderer and differs from the cartridge in graphics, timing, collision and reflections.

Walk east under the bridge, shoot the drone and open the red shutter. Shoot the amber sentry beyond the shutter. Turn north, then west up the purple approach. Cross the bridge south and turn around on the lift. Press E or Space to descend. Look west toward the mirror, then follow the north passage back past the magenta scout. Each hovering drone takes three hits. Drones do not fire back.

## Renderer

Hoist casts 320 wall rays per view on the emulated 68000. Generated code follows horizontal and vertical runs in each quadrant. Every sixteenth ray also checks the bridge, raised surfaces, gate and mirror. Twin used an eight-pixel interval for these features, so watch for coarser edges there.

80 scenery sprites span four pixels each. A strip can split at pixel 1, 2 or 3. Its endpoints select two of 25 projected wall heights (Twin used 44), and interior samples place the split. The strip shares a texture coordinate. Multiple edges in four pixels can disappear. Floor and ceiling tiles carry four horizontal samples. The 128 MiB graphics ROM has 5,716 free tiles.

Hoist bakes fine highlights into rails, vents and lamp housings. Each of six drone strips checks its own four-pixel wall depth and shooting respects the visibility mask. Gate and mirror checks still use the center group. Drones still disappear above ground level and when the center leaves the viewport.

The 68000 reads a fixed sequence of 300 return addresses during solid traversal with interrupts masked and restores the stack before upload. Keep the return list synchronized with the ray order. The upload branches directly to precomputed offsets checked against the assembled transfer table by pack.py.

## Lift and bridge

The lift has 6,720 tiles covering 14 projected heights and 64 horizontal positions. A nearer raised lift hides bridge strips behind it. A nearer deck keeps its underside visible above the lift. A continuous edge light separates it from the ribbed underside. While riding, the floor panel lights change to amber. The renderer still quantizes platform edges in 16-pixel groups, so the chevrons may step during motion. Height-specific VRAM writers keep the layer pass within the measured frame budget.

## Results

Geolith at 59.599484 Hz completed 1,996 recorded views, 7,870 extended views, 2,750 spin views, 328 firing views and two 512-view bridge rotations without missed swaps. Neither bridge clip contains a repeated raw frame. Run python extended.py and python audit/bridge.py to repeat the additional tests. Lift-Comparison.mp4 pairs the Prism and Hoist lift approach, bridge underpass and elevator ride. Recreate it with python compare_lift.py with IonMaze-Prism beside this folder. Physical hardware remains untested.

The CPU test compares packed strip selections against a scalar traversal using the same quantized crossing tables. Across 1,150,080 reference samples, 1,903 projected heights differed after packing. This measures packing alone and excludes texture and layer errors.

## Reproduce

Build with python build_win.py PATH_TO_SGDK_BIN or bash build.sh with GNU m68k-linux-gnu binutils and zip. Install Python 3, NumPy and Pillow. After building, run python test.py with Unicorn 2.1.4 for CPU checks. On Windows, python controls_test.py and python stress.py use the bundled Geolith capture program. Run python showcase.py with FFmpeg and ffprobe on PATH to reproduce the gameplay recording.

Geolith came from https://buildbot.libretro.com/nightly/windows/x86_64/latest/geolith_libretro.dll.zip. Source and headers are at https://github.com/libretro/geolith-libretro. Rebuild the recorder with gcc -O2 -I PATH_TO_GEOLITH/libretro capture.c runtime/geolith_libretro.dll -o runtime/ioncap.exe

## License

Original Ion Maze work is distributed under the [MIT license](LICENSE). See the [third-party notices](web/licenses/README.md) for the bundled emulator.
