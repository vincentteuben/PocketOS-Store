"""Build downloadable RAITH previews and a deterministic catalogue; never run app JS."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

if __package__:
    from .chronicles import parse_journal, story_html, story_text, founder_html, STYLE, esc, page
    from . import portable
else:
    from chronicles import parse_journal, story_html, story_text, founder_html, STYLE, esc, page
    import portable

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_BLOB = "abbbc84122f19245a7cd92129fade24a96534bcb"
BEGIN = b"// BEGIN APPLICATION: replace only this block for a new app.\n"
END = b"// END APPLICATION\n"
# Exact vendored PocketOS-Contracts V1 schema. No network dependency.
SCHEMA_PATH = ROOT / "vendor" / "ApplicationManifest.schema.json"
SCHEMA_BLOB = "1258dd94f813f31dd51c3288839cb071d7f311ce"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
FIELDS = set(SCHEMA["required"])
PROPERTIES = SCHEMA["properties"]
OPTIONAL_FIELDS = set(PROPERTIES) - FIELDS
FILES = {"app.json", "app.js", "LICENSE", "JOURNAL.md"}
JOURNAL_NOTICE = "> Fictional office story — not a test or release report."
JOURNAL_MAX_BYTES = 32768

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate_text(value, label, maximum):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(ord(c) < 32 for c in value):
        raise ValueError(f"Invalid {label}")
    # Reject isolated surrogate code points, even when escaped in JSON.
    value.encode("utf-8")

def validate_manifest(m, directory_name):
    if not isinstance(m, dict) or not FIELDS <= set(m) <= set(PROPERTIES):
        raise ValueError("Invalid manifest fields")
    if not isinstance(m["id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,62}[a-z0-9]", m["id"]) or m["id"] != directory_name:
        raise ValueError("Invalid id or directory mismatch")
    if not isinstance(m["version"], str) or not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", m["version"]) or len(m["version"]) > PROPERTIES["version"]["maxLength"]:
        raise ValueError("Invalid version")
    for key in ("name", "description", "author", "method-of-birth", "spark-creator"):
        if key in m:
            validate_text(m[key], key, PROPERTIES[key]["maxLength"])
    if "place-of-birth" in m:
        country = m["place-of-birth"]
        if not isinstance(country, str) or country not in PROPERTIES["place-of-birth"]["enum"]:
            raise ValueError("Invalid place-of-birth (expected ISO 3166-1 alpha-2)")
    if m["license"] != PROPERTIES["license"]["const"] or m["format"] != PROPERTIES["format"]["const"]:
        raise ValueError("Unsupported license or format")

def read_app(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"Not a regular app directory: {directory}")
    entries = list(directory.iterdir())
    if {p.name for p in entries} != FILES or any(p.is_symlink() or not p.is_file() for p in entries):
        raise ValueError(f"{directory}: expected only app.json, app.js, LICENSE and JOURNAL.md regular files")
    if (directory / "app.json").stat().st_size > 8192:
        raise ValueError("Manifest too large")
    def unique_keys(pairs):
        data = {}
        for key, value in pairs:
            if key in data:
                raise ValueError(f"Duplicate manifest key: {key}")
            data[key] = value
        return data
    m = json.loads((directory / "app.json").read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    validate_manifest(m, directory.name)
    license_file = directory / "LICENSE"
    if license_file.stat().st_size > 16384:
        raise ValueError("License too large")
    license_text = license_file.read_text(encoding="utf-8")
    if "--" in license_text or "MIT License" not in license_text or "Copyright" not in license_text or "Permission is hereby granted" not in license_text:
        raise ValueError("Missing MIT license text")
    path = directory / "app.js"
    if not 0 < path.stat().st_size <= 131072:
        raise ValueError("Empty or oversized application")
    code = path.read_bytes()
    text = code.decode("utf-8")
    if re.search(r"<\s*/?\s*script\b", text, re.I) or "BEGIN APPLICATION" in text or "END APPLICATION" in text or "\x00" in text:
        raise ValueError("Application contains unsafe HTML boundaries or reserved markers")
    journal_path = directory / "JOURNAL.md"
    if not 0 < journal_path.stat().st_size <= JOURNAL_MAX_BYTES:
        raise ValueError("Missing or oversized journal")
    journal = journal_path.read_bytes()
    journal_text = journal.decode("utf-8")
    chapters = parse_journal(journal, require_crown=True)
    bodies = "\n".join(body for _, body in chapters)
    if any(ord(c) < 32 and c not in "\r\n\t" for c in journal_text) or re.search(r"<|>|https?://|!\[|\]\(", bodies, re.I):
        raise ValueError("Journal must use plain Markdown prose without raw HTML, URLs, links or images")
    return m, code, license_text, journal

def load_template():
    data = (ROOT / "vendor" / "raith-app.html").read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if blob != TEMPLATE_BLOB or data.count(BEGIN) != 1 or data.count(END) != 1:
        raise ValueError("Pinned RAITH runner changed or invalid markers")
    return data

def render(template, code):
    start, body = template.split(BEGIN, 1)
    _, end = body.split(END, 1)
    return start + BEGIN + code.rstrip(b"\r\n") + b"\n" + END + end

def syntax_check(html):
    # The source contains one fixed script element; application boundaries were rejected.
    script = html.split(b"<script>", 1)[1].rsplit(b"</script>", 1)[0]
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "preview.js"
        js.write_bytes(script)
        subprocess.run(["node", "--check", str(js)], check=True)

def provenance_html(m):
    # Metadata is a user declaration, not verified identity or geography.
    parts = []
    country = m.get("place-of-birth")
    if country:
        flag = "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in country)
        parts.append(f'<p>Place of birth: <span aria-hidden="true">{flag}</span> {esc(country)}</p>')
    if "method-of-birth" in m:
        parts.append(f'<p>Method of birth: {esc(m["method-of-birth"])}</p>')
    if "spark-creator" in m:
        parts.append(f'<p>Original spark: {esc(m["spark-creator"])}</p>')
    return '<div class="app-provenance">' + "".join(parts) + "</div>" if parts else ""

def preview_document(runner, m, journal, license_header, mode):
    # HTML is a complete UTF-8 document, not a fragment for an unspecified viewer.
    # Story and instructions are visible even when scripts are stripped/disabled.
    body, script = runner.split(b"<script>", 1)
    help_text = ("This preview uses the original embedded ATUM and RAITH binaries. "
                 "No installation or network is required." if mode == "portable" else
                 "This legacy preview requires the exact ATUM-managed RAITH runtime on this origin. "
                 "Prefer the portable preview if storage is unavailable.")
    header = (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
              '<meta name="viewport" content="width=device-width, initial-scale=1">'
              f'<title>{esc(m["name"])} · PocketOS</title><style>{STYLE}</style></head>'
              f'<body><main><h1>{esc(m["name"])}</h1>{provenance_html(m)}<div class="preview-help">'
              f'<p>{help_text}</p><p>If the status stays NOT STARTED, the file viewer is not executing '
              'JavaScript. Download/open this HTML as a page in a full browser (e.g. Safari), in an isolated '
              'profile. The story below is always readable, even without JavaScript.</p>'
              '<a href="#story">Read the episode while you wait</a></div>')
    return (header.encode("utf-8") + license_header + body + story_html(journal).encode("utf-8") +
            founder_html().encode("utf-8") + b"<script>" + script + b"</main></body></html>\n")


def build_app(directory, output, template):
    m, code, license_text, journal = read_app(directory)
    upstream_license = (ROOT / "vendor" / "raith-LICENSE").read_bytes()
    license_header = (b"<!--\nRAITH runtime license:\n" + upstream_license +
                      b"\nATUM runtime license:\n" + (ROOT / "vendor/atum-LICENSE").read_bytes() +
                      b"\nApplication license:\n" + license_text.encode("utf-8") + b"\n-->\n")
    portable_fragment = portable.render_template(template).split(b"<body>", 1)[1].rsplit(b"</body>", 1)[0]
    html = preview_document(render(portable_fragment, code), m, journal, license_header, "portable")
    installed = preview_document(render(portable.installed_template(template), code), m, journal, license_header, "installed")
    syntax_check(html)
    syntax_check(installed)
    target = output / m["id"]
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.html").write_bytes(html)
    (target / "installed.html").write_bytes(installed)
    (target / "LICENSE").write_text(license_text, encoding="utf-8")
    (target / "RAITH-LICENSE").write_bytes(upstream_license)
    (target / "ATUM-LICENSE").write_bytes((ROOT / "vendor/atum-LICENSE").read_bytes())
    (target / "PocketOS-LICENSE").write_bytes((ROOT / "vendor/pocketos-LICENSE").read_bytes())
    # Keep the story and both licenses bundled alongside the downloadable HTML.
    (target / "JOURNAL.md").write_bytes(journal)
    (target / "JOURNAL.txt").write_bytes(journal)
    (target / "JOURNAL.html").write_text(page(m["name"], story_html(journal), "draft"), encoding="utf-8")
    (target / "STORY.txt").write_text(story_text(journal), encoding="utf-8")
    info = {**m, "preview": f'{m["id"]}/index.html', "sha256": digest(html),
            "journal": f'{m["id"]}/JOURNAL.md', "journal_text": f'{m["id"]}/JOURNAL.txt',
            "journal_sha256": digest(journal),
            "reader": f'{m["id"]}/JOURNAL.html', "story_text": f'{m["id"]}/STORY.txt',
            "installed_preview": f'{m["id"]}/installed.html', "installed_preview_sha256": digest(installed),
            "runtime": portable.runtime_metadata()}
    (target / "preview.json").write_text(json.dumps({**info,
        "build_status": "assembled-syntax-checked", "runtime_execution": "not-run"},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    guide = (f'{m["name"]} v{m["version"]}\n\n'
             'Preview assembled and syntax-checked; the application was NOT run by this builder.\n'
             'Read STORY.txt or JOURNAL.html first (no JavaScript required; story begins immediately).\n'
             'Open index.html in a script-capable full browser. It embeds the exact pinned ATUM stage 0 '
             'and RAITH ABI 1 binary, verifies both, and performs no installation or storage access.\n'
             'If NOT STARTED persists, the file viewer may not execute scripts: open the downloaded file '
             'in Safari or another full browser; if unavailable, read the story and report runtime not-run.\n'
             'installed.html is the legacy origin-local runner. Run only on a disposable separate '
             'origin/profile without sensitive data; do not silently install the runtime.\n'
             'Runtime guidance: https://github.com/vincentteuben/RAITH/blob/57a67d24b465942a884c32b71131ed6974bb009c/llms.txt\n'
             'Review JOURNAL.md (fiction; identical JOURNAL.txt fallback), preview.json (build status and hashes), and the included licenses.\n'
             'Only submit after the user accepts this specific app revision and approves submission.\n')
    (target / "README.txt").write_text(guide, encoding="utf-8")
    return info

def build_catalog(output):
    template = load_template()
    portable.load_payload()  # Validate pins even for an empty catalogue.
    entries = []
    apps = ROOT / "apps"
    for directory in sorted(apps.iterdir()):
        if directory.name == ".gitkeep":
            continue
        entries.append(build_app(directory, output, template))
    output.mkdir(parents=True, exist_ok=True)
    catalogue = {"schema": 1, "runtime": {"format": "raith-web-v1",
                 "source": "57a67d24b465942a884c32b71131ed6974bb009c",
                 "template_git_blob": TEMPLATE_BLOB, **portable.runtime_metadata()}, "apps": entries}
    (output / "catalog.json").write_text(json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return catalogue

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("--output", type=Path, default=Path("dist"))
    preview = sub.add_parser("preview")
    preview.add_argument("app", type=Path)
    preview.add_argument("--output", type=Path, default=Path("preview"))
    args = parser.parse_args()
    try:
        # Refuse stale output; never overwrite existing preview directories or traverse symlinks.
        if args.output.exists() or args.output.is_symlink():
            raise ValueError("Output directory already exists; choose a fresh path")
        if args.command == "build":
            result = build_catalog(args.output)
            print(f"Built {len(result['apps'])} catalogue entries (not execution acceptance)")
        else:
            result = build_app(args.app, args.output, load_template())
            print(f"Preview built: {args.output / result['preview']} (assembly/syntax only; not run)")
            print(f"Read opening guidance: {args.output / result['id'] / 'README.txt'}")
            print(f"Read the fictional office chapter first: {args.output / result['reader']}")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Store build failed: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
