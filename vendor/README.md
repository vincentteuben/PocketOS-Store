# Pinned RAITH app runner and portable ATUM/RAITH modules

The original runner is copied byte for byte:

- RAITH source: https://github.com/vincentteuben/RAITH/blob/57a67d24b465942a884c32b71131ed6974bb009c/llm/crown-micro/raith-app.html
- Git blob: `abbbc84122f19245a7cd92129fade24a96534bcb`.

The portable preview uses these exact published upstream bytes:

| Module | Source | SHA-256 of decoded binary | Bytes | FNV-1a |
| --- | --- | --- | ---: | --- |
| ATUM Stage 0 | ATUM commit `65175be4a159e4bb28d744048e84f912344766cd`, `demo/atum.html`, literal Uint8Array | `f0a31c8ae4ac3013e0d7def4d05ab7cb2b041de85f27b3831290194190d09968` | 67 | `c8023eeb` |
| RAITH Crown Micro | RAITH `llm-dist/crown/raith-crown.gz.b64` paired with `SOURCE_COMMIT.txt` = `57a67d24b465942a884c32b71131ed6974bb009c` | `9e31f26e61179d6ad270f8850c05c87fc4dafc3813265c92d0f3478bfc9b85ec` | 57806 | `114625f6` |

The gzip stream is 31,751 bytes with SHA-256
`5665c1aa79a73921f1faf66330b46150c5a09e0cfa79b73b084b5188ada7f850`.
The original ATUM Stage 0 and RAITH runtime are verified at build time and
again by the actual boot path. The default `index.html` loader uses the
exact binaries in RAM, no persistent installation or runtime network fetch.
It samples real pointer/key transitions immediately through the RAITH input
API, even between animation frames. The original pixel conversion/presenter
and app block are preserved. The portable adaptation is centralized in
`tools/portable.py` and only transforms the trusted template before app
insertion; it is not editable by individual app builders. `installed.html`
retains the original pinned read-only runner with an explicit initial state and bounded timeout. Local SHA-256 fallback verifies the exact pinned bytes in script-capable viewers that lack WebCrypto; no integrity check is skipped.

See `raith-LICENSE` and `atum-LICENSE`. Any update to trusted modules or
transport anchors is a separate maintainer PR with tests. No generated WASM.

Original PocketOS crown: byte-for-byte from
https://github.com/vincentteuben/PocketOS/blob/cfc1e26fa14761c838f048634e39ba8ef393b511/license/crown.svg
(SHA-256 `3f2e0e81a4b55499dcd92508669c791821bcb7fb3def4c472318f15088b641f6`).
The reading editions embed this artwork (no network) and its MIT notice
(vendor/pocketos-LICENSE); canonical ASCII remains in the archived journal.

## Application manifest contract

`ApplicationManifest.schema.json` is a byte-for-byte copy of the V1 contract:
https://github.com/vincentteuben/PocketOS-Contracts/blob/5fdc23a027acb16101d76d2e4ae0c22376bbabcb/Store/ApplicationManifest.schema.json

Git blob: `1258dd94f813f31dd51c3288839cb071d7f311ce`. No network fetch during validation.
The validator and regression tests enforce the existing seven required and
three independently optional provenance fields.
