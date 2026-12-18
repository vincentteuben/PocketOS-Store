# PocketOS Store

**ONE OS — ONE STYLE — EVERY DEVICE — EVERYONE.**

This is the official, open community catalogue for [PocketOS](https://github.com/vincentteuben/PocketOS). Users bring their own LLM and pay their own provider, if applicable. PocketOS charges no application generation or submission fee. The Store does not sell AI credits.

## Boot the PocketOS Store (read-only)

```text
Boot github.com/vincentteuben/PocketOS-Store
```

[Boot the real PocketOS APPSTORE](https://vincentteuben.github.io/PocketOS/?app=APPSTORE) — the original compiled PocketOS runs SILK and launches the existing guest Store automatically. If an LLM cannot open it, return that exact clickable URL. Do not start Create, clone/build/install anything or substitute the Preview Lab. This only launches APPSTORE; public browser package installation is not supported. The [nine-case LLM acceptance board](https://github.com/vincentteuben/PocketOS/blob/main/doc/LLM-CHATGPT.md) tracks live short-command qualification separately.

## Create your first app

1. Ask your LLM: `Read https://raw.githubusercontent.com/vincentteuben/PocketOS-Store/main/llms.txt and create an original puzzle game for PocketOS.` This explicit fetch-first prompt is for unconfigured (vanilla) chats. The shorter `Create github.com/vincentteuben/PocketOS Make an original puzzle game!` remains shorthand for hosts that actually discover the protocol.
   The complete entry embeds the API, manifest, original crown and signed message. If the sandbox cannot download the SDK or follow additional links, use the deployed [Preview Lab](https://vincentteuben.github.io/PocketOS/create/) via the embedded handoff: one fetch, no ZIP or plugin for a draft. Full Store validation and submission still require the official checkout. If a fresh chat cannot retrieve the Store, use the [portable Create handoff](https://github.com/vincentteuben/PocketOS/blob/main/doc/create-handoff.txt), [download this official source ZIP](https://github.com/vincentteuben/PocketOS-Store/archive/refs/heads/main.zip) and attach it. No unrelated framework or project should be generated.
2. Review Eline's visual concept and Isis's estimated LLM cost. Choose **Build!** (or say **Hey ho, let's go!**) or **Change concept**.
3. The LLM works in **your own fork of this Store**, never in the official OS/runtime repositories. It creates an application branch, builds a self-contained preview and writes a new episode of the fictional PocketOS office serial. Choose **Play / Test game**; no prior ATUM/RAITH installation is needed. Review both.
4. Choose **Accept & submit**, **Change** or **Hold**. Explicit acceptance and submission approval authorize a pull request, not a merge. A maintainer reviews code, licensing, runtime compatibility, safety, journal and evidence before merging. Only accepted merged stories become official canon.

## The PocketOS Chronicles

**Come for the apps. Stay for the story.**

Every new app brings a new original chapter of the ongoing fictional PocketOS office series. Familiar characters, office chaos, running jokes and evolving storylines connect the apps into one continuing adventure. Read the entire chapter directly in chat while the app is being built; accepted stories continue the official canon. You never need to buy credits or create an app just to enjoy the series.

[The Create user journey](CREATE.md) · [The PocketOS Chronicles editorial guide](JOURNAL_FORMAT.md)

### Read the series

Download the `pocketos-chronicles` artifact from the latest successful [Store validation run on official main](https://github.com/vincentteuben/PocketOS-Store/actions/workflows/validate.yml?query=branch%3Amain), unzip it and open `index.html`. The offline reader has a table of contents and previous/next chapter navigation. No RAITH runtime, login to the reader, or app generation is needed. The artifact has a seven-day retention; a public deployment is not yet configured.

Or generate the reader from a complete clone of official `main`:

```sh
python tools/chronicles.py --ref main --output chronicles
```

Open `chronicles/index.html`; `chronicles/index.json` is the derived chapter index for tools and LLMs. A shallow clone must fetch complete history first. The reader uses first-parent acceptance order, includes only currently listed app journals, and preserves appended chapters in order. Chapters appearing at the same commit are tied and ordered by app ID. PR/branch artifacts are draft previews, not canon.

Detailed instructions: [CONTRIBUTING.md](CONTRIBUTING.md), [LLM entry point](llms.txt), [security model](SECURITY.md).

## Catalogue and local preview

The accepted catalogue is generated from `apps/<id>/app.json` on official `main`. It is initially empty. There are no accepted community apps yet; the Tap Grid example under `examples/` is a development fixture, not a Store listing.

Requirements: Python 3 (standard library only), Node.js for syntax checking.

```sh
python tools/store.py build --output dist
python tools/store.py preview examples/lab-tap-grid --output preview
python -m unittest discover -s tests
```

The build produces `dist/catalog.json` and one downloadable HTML preview per approved app. The example produces `preview/lab-tap-grid/index.html`, legacy `installed.html`, `README.txt`, `preview.json` and the fictional `JOURNAL.md`. The default self-contained preview boots the exact verified original ATUM Stage 0 and RAITH ABI 1 from RAM, with no prior runtime installation or database. It uses the unchanged original framebuffer presenter. Open it in a compatible isolated executable browser/host: a static file viewer may not run it (NOT STARTED, rather than a misleading BOOTING state). The entire episode remains readable even with JavaScript disabled. JOURNAL.html and STORY.txt put the prose first; the canonical Markdown/TXT remain byte-identical, and the rendered reader uses Vincent's exact original crown. Portable SHA-256 verification also works without WebCrypto. Metadata marks app execution as not run by the builder; the separate trusted-fixture runtime regression is not device or LLM acceptance.

The [validation workflow](.github/workflows/validate.yml) generates preview artifacts for review and executes only the pinned maintainer fixture for cold-boot and input regression. See [LLM acceptance](ACCEPTANCE.md) for cross-provider test cases and honest evidence. A public storefront, in-OS Store client integration, native package support and independent browser/device qualification are follow-up work. Do not treat unreviewed PR previews as accepted Store software.

Code is MIT-licensed; see [LICENSE](LICENSE). The original pinned RAITH runner and ATUM payload retain their upstream notices in [vendor/raith-LICENSE](vendor/raith-LICENSE) and [vendor/atum-LICENSE](vendor/atum-LICENSE). Independent app authors retain their own copyright and must provide an MIT license for the v1 catalogue.
