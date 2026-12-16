"""Build downloadable RAITH previews and a deterministic catalogue; never run app JS."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_BLOB = "abbbc84122f19245a7cd92129fade24a96534bcb"
BEGIN = b"// BEGIN APPLICATION: replace only this block for a new app.\n"
END = b"// END APPLICATION\n"
FIELDS = {"id", "name", "description", "version", "author", "license", "format"}
FILES = {"app.json", "app.js", "LICENSE", "JOURNAL.md"}
JOURNAL_NOTICE = "> Fictional office story — not a test or release report."
JOURNAL_MAX_BYTES = 32768

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate_text(value, label, maximum):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(ord(c) < 32 for c in value):
        raise ValueError(f"Invalid {label}")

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
    if not isinstance(m, dict) or set(m) != FIELDS:
        raise ValueError(f"{directory}: invalid manifest fields")
    if not isinstance(m["id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,62}[a-z0-9]", m["id"]) or m["id"] != directory.name:
        raise ValueError("Invalid id or directory mismatch")
    if not isinstance(m["version"], str) or not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", m["version"]) or len(m["version"]) > 32:
        raise ValueError("Invalid version")
    for key, size in (("name", 80), ("description", 300), ("author", 80)):
        validate_text(m[key], key, size)
    if m["license"] != "MIT" or m["format"] != "raith-web-v1":
        raise ValueError("Unsupported license or format")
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
    journal_lines = journal_text.splitlines()
    if not journal_lines or not re.fullmatch(r"# \S.*", journal_lines[0]):
        raise ValueError("Journal must begin with a chapter title")
    body = [line.strip() for line in journal_lines[1:] if line.strip()]
    if len(body) < 2 or body[0] != JOURNAL_NOTICE:
        raise ValueError("Journal requires fiction notice and a story")
    if any(ord(c) < 32 and c not in "\r\n\t" for c in journal_text) or re.search(r"<|>|https?://|!\[|\]\(", "\n".join(body[1:]), re.I):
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

def build_app(directory, output, template):
    m, code, license_text, journal = read_app(directory)
    upstream_license = (ROOT / "vendor" / "raith-LICENSE").read_bytes()
    license_header = b"<!--\nRAITH runtime license:\n" + upstream_license + b"\nApplication license:\n" + license_text.encode("utf-8") + b"\n-->\n"
    html = license_header + render(template, code)
    syntax_check(html)
    target = output / m["id"]
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.html").write_bytes(html)
    (target / "LICENSE").write_text(license_text, encoding="utf-8")
    (target / "RAITH-LICENSE").write_bytes((ROOT / "vendor" / "raith-LICENSE").read_bytes())
    # Keep the story and both licenses bundled alongside the downloadable HTML.
    (target / "JOURNAL.md").write_bytes(journal)
    info = {**m, "preview": f'{m["id"]}/index.html', "sha256": digest(html),
            "journal": f'{m["id"]}/JOURNAL.md', "journal_sha256": digest(journal)}
    (target / "preview.json").write_text(json.dumps({**info,
        "build_status": "assembled-syntax-checked", "runtime_execution": "not-run"},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    guide = (f'{m["name"]} v{m["version"]}\n\n'
             'Preview assembled and syntax-checked; the application was NOT run by this builder.\n'
             'To open index.html, use a supported host with the exact compatible ATUM-managed '
             'RAITH ABI 1 runtime on the same permitted origin. Run only on a disposable '
             'separate origin/profile without sensitive data; do not silently install the runtime.\n'
             'Runtime guidance: https://github.com/vincentteuben/RAITH/blob/57a67d24b465942a884c32b71131ed6974bb009c/llms.txt\n'
             'Review JOURNAL.md (fiction), preview.json (build status and hashes), and both licenses.\n'
             'Only submit after the user accepts this specific app revision and approves submission.\n')
    (target / "README.txt").write_text(guide, encoding="utf-8")
    return info

def build_catalog(output):
    template = load_template()
    entries = []
    apps = ROOT / "apps"
    for directory in sorted(apps.iterdir()):
        if directory.name == ".gitkeep":
            continue
        entries.append(build_app(directory, output, template))
    output.mkdir(parents=True, exist_ok=True)
    catalogue = {"schema": 1, "runtime": {"format": "raith-web-v1",
                 "source": "57a67d24b465942a884c32b71131ed6974bb009c",
                 "template_git_blob": TEMPLATE_BLOB}, "apps": entries}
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
            print(f"Read the fictional office chapter: {args.output / result['journal']}")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Store build failed: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
