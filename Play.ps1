$ErrorActionPreference='Stop'
$root=$PSScriptRoot.Replace('\','/')
$ra = $env:IONMAZE_RETROARCH
if (-not $ra) {
    $retroArchCommand = Get-Command retroarch.exe -ErrorAction SilentlyContinue
    $ra = if ($retroArchCommand) { $retroArchCommand.Source } else { 'C:/RetroArch-Win64/retroarch.exe' }
}
if (-not (Test-Path -LiteralPath $ra)) {
    throw 'Install RetroArch and set IONMAZE_RETROARCH to the path to retroarch.exe.'
}
@"
system_directory = "$root/test-system"
core_options_path = "$root/runtime/options.cfg"
savefile_directory = "$root/runtime"
savestate_directory = "$root/runtime"
screenshot_directory = "$root/runtime"
config_save_on_exit = "false"
video_fullscreen = "false"
video_windowed_fullscreen = "false"
video_scale = "4.0"
video_smooth = "false"
video_shader_enable = "false"
input_player1_a = "space"
input_player1_b = "ctrl"
input_player1_y = "c"
input_player1_x = "shift"
input_player1_start = "enter"
input_player2_up = "w"
input_player2_down = "s"
input_player2_left = "a"
input_player2_right = "d"
input_player2_a = "e"
input_player2_y = "q"
input_player2_x = "r"
input_exit_emulator = "escape"
input_recording_toggle = "nul"
input_toggle_fast_forward = "nul"
input_hold_fast_forward = "nul"
input_rewind = "nul"
input_hold_slowmotion = "nul"
input_save_state = "nul"
input_load_state = "nul"
input_reset = "nul"
input_pause_toggle = "nul"
input_frame_advance = "nul"
input_shader_next = "nul"
input_shader_prev = "nul"
input_player1_l = "nul"
input_player1_r = "nul"
input_player1_up = "up"
input_player1_down = "down"
input_player1_left = "left"
input_player1_right = "right"
"@ | Set-Content -Encoding utf8NoBOM "$root/runtime/ion.cfg"
& $ra -c "$root/runtime/ion.cfg" -L "$root/runtime/geolith_libretro.dll" "$root/IonMaze.neo" @args
