# Ion Maze

A first-person Neo Geo raycaster. Fight hovering drones, cross the bridge, ride the lift, and find your reflection in the west mirror.

[Play Hoist in your browser](https://imperishableneet.github.io/ion-maze/play.html) · [Download Hoist v0.1.0](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.1.0/IonMaze-Hoist.zip) · [Watch gameplay](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.1.0/IonMaze-Hoist.mp4) · [Watch the bridge and lift comparison](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.1.0/Lift-Comparison.mp4)

![Ion Maze concourse with the carbine, textured floor and illuminated bridge](screenshots/concourse.png)

| Lift approach | Player reflection | Drone encounter |
| --- | --- | --- |
| ![Steel lift panels with amber arrows](screenshots/lift.png) | ![The player suit reflected in a wall mirror](screenshots/mirror.png) | ![A magenta drone in a corridor](screenshots/scout.png) |

## Play on Windows

Extract the entire release ZIP, install RetroArch and PowerShell 7, then open **Play Ion Maze.cmd**. If the launcher can't find RetroArch, set the environment variable IONMAZE_RETROARCH to the full path to retroarch.exe.

For manual setup, use the included Geolith core in AES mode, set RetroArch's system directory to the extracted test-system folder, and load IonMaze.neo. The launcher sets up the keyboard bindings below.

| Action | Keyboard | Neo Geo pad |
| --- | --- | --- |
| Forward / backward | W / S or Up / Down | Up / Down |
| Turn | Q / R or Left / Right | Left / Right |
| Strafe | A / D | C + Left / Right |
| Run | Shift | D |
| Fire | Left Ctrl | A |
| Operate gate or lift | E or Space | B |
| Pause | Enter | Start |

Use Esc to exit RetroArch. The cartridge demo is silent.

## Renderer

Hoist casts **320 wall rays per view** and uses **128 MiB of graphics ROM**. Its 80 scenery sprites span four pixels each. A sprite can display two wall heights, with a boundary at any interior pixel. Floors and ceilings use precomputed texture samples. Bridges, lifts and mirrors use 16-pixel sampling, so their edges can step during movement.

Geolith completed **13,968 views at 59.599 Hz** across the recorded tour, extended route, spin and firing tests, and two bridge rotations without a missed refresh. Physical hardware remains untested.

<details>
<summary>Build and reproduce the tests</summary>

Install Python 3, NumPy, Pillow and GNU binutils for m68k. On Windows run python build_win.py PATH_TO_BINUTILS, where the directory contains as.exe, ld.exe and objcopy.exe. On Linux install zip and run bash build.sh with the m68k-linux-gnu tools on PATH. Both builds generate IonMaze.neo and the AES boot shim.

For emulator tests, copy ioncap.exe and geolith_libretro.dll from the release bundle into runtime. Run python controls_test.py, python stress.py and python extended.py from the repository root. To reproduce the videos, install FFmpeg and ffprobe, then run python showcase.py or python audit/bridge.py.

The CPU test, python test.py, requires Unicorn 2.1.4. It compares packed heights against a scalar traversal of the same quantized grid. It found 1,903 differences across 1,150,080 samples. This measures wall packing alone.

The Windows capture program uses the [Geolith libretro core](https://github.com/libretro/geolith-libretro). Its license is in [runtime/Geolith-LICENSE.txt](runtime/Geolith-LICENSE.txt).

</details>

## License

The original work by ImperishableNEET in this repository is available under the [MIT License](LICENSE). Third-party components and data retain their own licenses. See the [third-party notices](web/licenses/README.md) for both emulator builds.
