let col = 1, row = 1, previousKeys = 0;
const app = {
  frame(gpu) {
    const keys = gpu.keys(), pressed = keys & ~previousKeys;
    previousKeys = keys;
    col = Math.max(0, Math.min(3, col + ((pressed & 2) ? 1 : 0) - ((pressed & 1) ? 1 : 0)));
    row = Math.max(0, Math.min(2, row + ((pressed & 8) ? 1 : 0) - ((pressed & 4) ? 1 : 0)));
    const touch = gpu.contacts()[0];
    if (touch && touch.x >= 40 && touch.x < 760 && touch.y >= 88 && touch.y < 436) {
      col = Math.floor((touch.x - 40) / 180);
      row = Math.floor((touch.y - 88) / 116);
    }
    gpu.clear(0xffff);
    gpu.vectorText(40, 40, "Tap Grid", 30, 0x174c8eff);
    for (let y = 0; y < 3; y++) {
      for (let x = 0; x < 4; x++) {
        const selected = x === col && y === row;
        gpu.rect(40 + x * 180, 88 + y * 116, 164, 100, selected ? 0x041f : 0xe71c);
      }
    }
  },
  status() { return "Tap or use arrows"; }
};
