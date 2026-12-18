"use strict";

const canvas = document.querySelector("canvas");
const context = canvas.getContext("2d", { alpha: false });
const image = context.createImageData(320, 224);
const button = document.querySelector("button");
const overlay = document.querySelector(".start");
const status = document.querySelector("#status");
const held = new Set();
const port1 = {
    ArrowUp: 4, ArrowDown: 5, ArrowLeft: 6, ArrowRight: 7,
    ControlLeft: 0, ControlRight: 0, Space: 8, ShiftLeft: 9, ShiftRight: 9, Enter: 3,
};
const port2 = { KeyW: 4, KeyS: 5, KeyA: 6, KeyD: 7, KeyE: 8, KeyQ: 1, KeyR: 9 };
const keyMask = (map) => [...held].reduce((mask, key) =>
    Object.hasOwn(map, key) ? mask | (1 << map[key]) : mask, 0);

canvas.addEventListener("keydown", (event) => {
    if (!Object.hasOwn(port1, event.code) && !Object.hasOwn(port2, event.code)) return;
    event.preventDefault();
    held.add(event.code);
});
window.addEventListener("keyup", (event) => held.delete(event.code));
canvas.addEventListener("blur", () => held.clear());
document.addEventListener("visibilitychange", () => held.clear());

async function fetchAsset(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error(`Could not fetch ${path} (${response.status})`);
    return response;
}

async function loadCartridge(core) {
    const file = core.FS.open("/IonMaze.neo", "w");
    try {
        for (let i = 0; i < 3; i++) {
            const response = await fetchAsset(`web/cartridge-${i}.gz`);
            const reader = response.body.pipeThrough(new DecompressionStream("gzip")).getReader();
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                core.FS.write(file, value, 0, value.length);
            }
        }
    } finally {
        core.FS.close(file);
    }
}

function run(core) {
    const frameTime = 1000 / 59.599484;
    let lastTime = null;
    let elapsed = frameTime;
    function tick(now) {
        elapsed += lastTime === null ? 0 : Math.min(now - lastTime, 100);
        lastTime = now;
        let pixels;
        for (let count = 0; count < 3 && elapsed >= frameTime; count++) {
            pixels = core._step(keyMask(port1), keyMask(port2));
            elapsed -= frameTime;
        }
        if (elapsed > frameTime * 3) elapsed = frameTime;
        if (pixels !== undefined && core._rendered_frames()) {
            image.data.set(core.HEAPU8.subarray(pixels, pixels + image.data.length));
            context.putImageData(image, 0, 0);
        }
        requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
}

button.addEventListener("click", async () => {
    button.disabled = true;
    status.textContent = "Loading Neo Geo emulator and Hoist cartridge…";
    try {
        const core = await createGeolith();
        const bios = await fetchAsset("web/aes.zip");
        core.FS.writeFile("/aes.zip", new Uint8Array(await bios.arrayBuffer()));
        await loadCartridge(core);
        if (!core._boot()) throw new Error("Geolith could not boot the cartridge.");
        overlay.hidden = true;
        canvas.focus();
        status.textContent = "Hoist running in Geolith. Click the game to focus the controls.";
        run(core);
    } catch (error) {
        status.textContent = `${error.message} Reload the page to retry, or use the desktop release.`;
        console.error(error);
    }
});
