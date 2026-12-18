#include <emscripten.h>
#include <libretro.h>
#include <stdint.h>
#include <string.h>

static uint32_t frame[320 * 224];
static unsigned buttons[2];
static unsigned frames;

static bool environment(unsigned command, void *data) {
    switch (command) {
    case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:
        return *(enum retro_pixel_format *)data == RETRO_PIXEL_FORMAT_XRGB8888;
    case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
    case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:
        *(const char **)data = "/";
        return true;
    case RETRO_ENVIRONMENT_GET_VARIABLE: {
        struct retro_variable *option = data;
        const char *key = option->key;
        if (!strcmp(key, "geolith_system_type")) option->value = "aes";
        else if (!strcmp(key, "geolith_region")) option->value = "us";
        else if (!strcmp(key, "geolith_palette")) option->value = "resnet";
        else if (!strcmp(key, "geolith_sprlimit")) option->value = "96";
        else if (!strcmp(key, "geolith_overscan_t") || !strcmp(key, "geolith_overscan_b")) option->value = "8";
        else if (strstr(key, "overscan")) option->value = "0";
        else return false;
        return true;
    }
    default:
        return false;
    }
}

static void video(const void *pixels, unsigned width, unsigned height, size_t pitch) {
    if (!pixels || width != 320 || height != 224) return;
    for (unsigned y = 0; y < height; ++y) {
        const uint32_t *row = (const uint32_t *)((const char *)pixels + y * pitch);
        for (unsigned x = 0; x < width; ++x) {
            uint32_t rgb = row[x];
            frame[y * width + x] = 0xff000000u | ((rgb & 255) << 16) |
                (rgb & 0xff00) | ((rgb >> 16) & 255);
        }
    }
    ++frames;
}

static void poll(void) {}
static void audio(int16_t left, int16_t right) {}
static size_t batch(const int16_t *samples, size_t count) { return count; }
static int16_t input(unsigned port, unsigned device, unsigned index, unsigned id) {
    return port < 2 && id < 16 && ((buttons[port] >> id) & 1);
}

EMSCRIPTEN_KEEPALIVE bool boot(void) {
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_input_poll(poll);
    retro_set_input_state(input);
    retro_set_audio_sample(audio);
    retro_set_audio_sample_batch(batch);
    retro_init();
    struct retro_game_info game = {.path = "/IonMaze.neo"};
    return retro_load_game(&game);
}

EMSCRIPTEN_KEEPALIVE const uint32_t *step(unsigned first, unsigned second) {
    buttons[0] = first;
    buttons[1] = second;
    retro_run();
    return frame;
}

EMSCRIPTEN_KEEPALIVE unsigned rendered_frames(void) { return frames; }

