# Ion Maze: Arc

A first-person Neo Geo raycaster. Fight hovering drones, cross the bridge, ride the lift and find your reflection in the west mirror.

[Play Arc in your browser](https://imperishableneet.github.io/ion-maze/play.html) · [Download the Windows bundle](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.2.0/IonMaze-Arc.zip) · [Get the cartridge](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.2.0/IonMaze-Arc.neo) · [Watch the full tour](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.2.0/IonMaze-Arc.mp4) · [Compare bridge performance](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.2.0/Bridge-Comparison.mp4)

![The concourse and bridge from the starting corridor](screenshots/concourse.png)

| Bridge deck | Lift panels | Mirror | Drone |
| --- | --- | --- | --- |
| ![Bridge deck](screenshots/catwalk.png) | ![Lift panels](screenshots/lift.png) | ![Player reflection](screenshots/mirror.png) | ![Drone encounter](screenshots/scout.png) |

## Play on Windows

Extract the ZIP, install RetroArch and PowerShell 7, and run **Play Ion Maze.cmd**. If the launcher cannot find RetroArch, set IONMAZE_RETROARCH to the full path to retroarch.exe. For manual setup, load IonMaze.neo using the included Geolith core in AES mode and set the system directory to test-system. The demo is silent.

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

Walk east under the bridge, shoot the drone and open the red shutter. Shoot the amber sentry beyond the shutter. Turn north, then west up the purple approach. Cross the bridge south and turn around on the lift. Press E or Space to descend. Look west toward the mirror, then follow the north passage back past the magenta scout. Each hovering drone takes three hits. Drones do not fire back.

## Renderer

Arc traces 320 wall columns with 25 height levels. The first ray of each four-column strip samples the bridge, landings and lift directly. The shutter and overhead portal use 16-column spacing. The atlas covers 20 eye elevations and 6,400 wall patterns. Unseen combinations can fall back to two heights.

The generator groups adjacent rays when their first X and Y distances, quadrant and dominant axis match. If the first crossing is a solid wall, the remaining lanes reuse that decision. Each computes its own texture coordinate. Open cells and mirrors retain independent traversal. Run python audit/count.py to count eligible and reused crossings in the tour log.

The 68000 carries the face in the sign flag and the pre-scaled material in the low word. A single table holds four height offsets per depth. The kernel skips the mirror test for eastward rays and clears portal fields only on sampled strips.

The ground pass packs the first VRAM row and trim tile in a single lookup. It indexes the exit span by raw depth and skips the edge lookup for the closest 30 bins. The generator verifies the first 512 bins against Duet's projection data. The reflected player clears the full dividend before calculating the pose.

## Measured results

Geolith AES at 59.599484 Hz. Measurements use intervals between successive completed views. Physical hardware remains untested.

- Tour, 1,996 views. 48.89 FPS, 437 missed refreshes. Duet averaged 48.31 FPS with 466 misses.
- Extended route, 7,870 views. 52.55 FPS, 1,055 missed refreshes.
- Under the bridge, 512 turns. 46.80 FPS, 140 missed refreshes.
- Above the bridge, 512 turns. 57.79 FPS, 16 missed refreshes.

Bridge-Comparison.mp4 shows both cameras turning under the bridge in real time. The raw RGB comparison matched all 3,175 tested views. Run python audit/compare.py with a local IonMaze-Duet folder alongside this checkout to compare raw RGB by completed view. [Pixel comparison](audit/pixels.txt) · [CPU audit](audit/cpu.txt) · [Under the bridge](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.2.0/Under-Bridge.mp4) · [Above the bridge](https://github.com/ImperishableNEET/ion-maze/releases/download/v0.2.0/Above-Bridge.mp4)

## Build and verify

Install Python 3, NumPy, Pillow and GNU binutils for m68k. Run `python build_win.py PATH_TO_BINUTILS` on Windows or `bash build.sh` with zip and the m68k-linux-gnu tools on Linux. The build generates IonMaze.neo and the AES boot shim.

For the emulator tests, copy the Windows DLL and ioncap.exe from the release into runtime. Run `python controls_test.py`, `python showcase.py`, `python extended.py` and `python audit/bridge.py` from the repository root. Recording requires FFmpeg and ffprobe. For the CPU test install Unicorn 2.1.4, add the repository root to PYTHONPATH and run `python audit/direct.py`. The browser player uses the same cartridge. [Browser build instructions](web/README.md)

## License

The original game is available under the [MIT License](LICENSE). See the [Geolith license](runtime/Geolith-LICENSE.txt) and [third-party notices](web/licenses/README.md) for both emulator builds.
