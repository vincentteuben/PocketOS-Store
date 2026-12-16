# PocketOS Store

**ONE OS — ONE STYLE — EVERY DEVICE — EVERYONE.**

This is the official, open community catalogue for [PocketOS](https://github.com/vincentteuben/PocketOS). Users bring their own LLM and pay their own provider, if applicable. PocketOS charges no application generation or submission fee. The Store does not sell AI credits.

## Create your first app

1. Ask your LLM: `Create github.com/vincentteuben/PocketOS Make an original falling-block puzzle!`
2. Review Eline's visual concept and Isis's estimated LLM cost. Say **Hey ho, let's go!** to authorize the build.
3. The LLM works in **your own fork of this Store**, never in the official OS/runtime repositories. It creates an application branch, builds the preview and writes a new episode of the fictional PocketOS office serial. Review both.
4. Choose **Accept & submit**, **Change** or **Hold**. Explicit acceptance and submission approval authorize a pull request, not a merge. A maintainer reviews code, licensing, runtime compatibility, safety, journal and evidence before merging. Only accepted merged stories become official canon.

## The PocketOS Chronicles

**Come for the apps. Stay for the story.**

Every new app brings a new original chapter of the ongoing fictional PocketOS office series. Familiar characters, office chaos, running jokes and evolving storylines connect the apps into one continuing adventure. Read the full chapter with your preview; accepted stories continue the official canon. You never need to buy credits or create an app just to enjoy the series.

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

The build produces `dist/catalog.json` and one downloadable HTML preview per approved app. The example produces `preview/lab-tap-grid/index.html`, `README.txt`, `preview.json` and the fictional `JOURNAL.md` next to it. The preview metadata explicitly marks execution as not run by the builder. This is the original pinned RAITH/ATUM app runner with only its application block replaced. It requires the exact compatible RAITH runtime installed on the same permitted origin; no silent runtime install or fallback renderer. A generated HTML file is not proof of successful execution.

The [validation workflow](.github/workflows/validate.yml) generates preview artifacts for review. A public storefront, in-OS Store client integration, native package support and independent browser/device qualification are follow-up work. Do not treat unreviewed PR previews as accepted Store software.

Code is MIT-licensed; see [LICENSE](LICENSE). The original RAITH runner retains its upstream license in [vendor/raith-LICENSE](vendor/raith-LICENSE). Independent app authors retain their own copyright and must provide an MIT license for the v1 catalogue.
