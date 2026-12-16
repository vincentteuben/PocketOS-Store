"""Generate a read-only, offline Chronicles reader from a complete Git snapshot."""
import argparse
from dataclasses import dataclass
import html
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = re.compile(rb"apps/([a-z0-9][a-z0-9-]{1,62}[a-z0-9])/JOURNAL\.md")
NOTICE = "> Fictional office story — not a test or release report."
HEADING = re.compile(r"(?m)^# ([^\r\n]+)\r?$")
MAX_BYTES = 32768


@dataclass(frozen=True)
class Chapter:
    app_id: str
    ordinal: int
    title: str
    body: str
    commit: str

    @property
    def filename(self):
        return f"{self.app_id}-{self.ordinal}.html"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def parse_journal(raw):
    if not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("Missing or oversized journal")
    text = raw.decode("utf-8")
    headings = list(HEADING.finditer(text))
    if not headings or headings[0].start() != 0:
        raise ValueError("Journal must begin with a level-one chapter title")
    result = []
    for i, heading in enumerate(headings):
        title = heading.group(1).strip()
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        prose = text[heading.end():end].strip()
        if i == 0:
            lines = prose.splitlines()
            if not lines or lines[0].strip() != NOTICE:
                raise ValueError("Journal requires fiction notice")
            prose = "\n".join(lines[1:]).strip()
        if not title or not prose:
            raise ValueError("Each chapter needs a title and story")
        result.append((title, prose))
    return result


def entries(root, commit, *paths):
    records = git(root, "ls-tree", "-r", "-z", commit, "--", *paths).split(b"\0")
    result = {}
    for record in filter(None, records):
        metadata, path = record.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        if JOURNAL.fullmatch(path):
            if mode not in (b"100644", b"100755") or kind != b"blob":
                raise ValueError("Journal must be a regular Git blob")
            result[path] = oid.decode("ascii")
    return result


def collect(root, ref):
    if git(root, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("Complete Git history required; fetch with --unshallow")
    head = git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    current = entries(root, head, "apps")
    if not current:
        return head, []
    history = git(root, "rev-list", "--first-parent", "--reverse", head).decode().splitlines()
    states = {}
    chapters = []
    parent = None
    for commit in history:
        if parent is None:
            changed = current.keys()
        else:
            paths = git(root, "diff", "--no-ext-diff", "--no-renames", "--name-only", "-z",
                        parent, commit, "--", "apps").split(b"\0")
            changed = set(paths) & current.keys()
        parent = commit
        if not changed:
            continue
        tree = entries(root, commit, *(p.decode() for p in sorted(changed)))
        # Within a single accepted revision simultaneous chapters are tied;
        # use app ID for a stable order, not an invented separate timeline.
        for path in sorted(changed):
            app_id = JOURNAL.fullmatch(path).group(1).decode("ascii")
            if path not in tree:
                states.pop(path, None)
                chapters = [chapter for chapter in chapters if chapter.app_id != app_id]
                continue
            raw = git(root, "cat-file", "blob", tree[path])
            parsed = parse_journal(raw)
            old_raw, old_parsed = states.get(path, (b"", []))
            if old_raw and (not raw.startswith(old_raw) or parsed[:len(old_parsed)] != old_parsed):
                raise ValueError(f"{app_id}: accepted chapter rewritten at {commit[:12]}")
            for ordinal, (title, body) in enumerate(parsed[len(old_parsed):], len(old_parsed) + 1):
                chapters.append(Chapter(app_id, ordinal, title, body, commit))
            states[path] = (raw, parsed)
    if set(states) != set(current):
        raise ValueError("Incomplete journal history")
    return head, chapters


STYLE = """
:root { color-scheme: light dark; --paper:#f8f6f0; --ink:#242a30;
  --muted:#58636d; --line:#d8dfe3; --accent:#145d99; }
@media(prefers-color-scheme:dark) { :root { --paper:#151b20; --ink:#edf1f3;
  --muted:#abbac6; --line:#34434d; --accent:#91caff; } }
* { box-sizing:border-box; }
body { margin:0; background:var(--paper); color:var(--ink);
  font:17px/1.65 system-ui,sans-serif; }
main { max-width:760px; padding:clamp(20px,5vw,56px); margin:auto; }
a { color:var(--accent); text-underline-offset:.2em; }
a:focus-visible { outline:3px solid var(--accent); outline-offset:4px; }
header { border-bottom:1px solid var(--line); padding-bottom:1.5rem; }
h1 { font:600 clamp(2rem,6vw,3.8rem)/1.12 Georgia,serif; margin:.6em 0; overflow-wrap:anywhere; }
p,li { overflow-wrap:anywhere; }
small,.meta { color:var(--muted); font-size:.85rem; }
article { font:clamp(1.13rem,2.6vw,1.3rem)/1.8 Georgia,serif; margin:2rem 0; }
article p { margin:0 0 1.4em; white-space:pre-line; }
ol { padding-left:1.5rem; }
li { padding:1rem .25rem; border-bottom:1px solid var(--line); }
li a { font:600 1.35rem/1.4 Georgia,serif; }
nav { display:flex; flex-wrap:wrap; gap:1rem; justify-content:space-between;
  padding:1.5rem 0; border-top:1px solid var(--line); }
footer { margin-top:2rem; border-top:1px solid var(--line); padding-top:1rem; }
"""


def esc(value):
    return html.escape(str(value), quote=True)


def page(title, contents, head):
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        'style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">'
        f'<title>{esc(title)} · The PocketOS Chronicles</title><style>{STYLE}</style></head>'
        f'<body><main>{contents}<footer><small>Fictional office serial. Source snapshot: '
        f'{esc(head[:12])}. Canon only when built from accepted official main; '
        'branch/PR snapshots are unpublished previews.</small></footer></main></body></html>\n'
    )


def prose_html(body):
    # Plain text, never arbitrary Markdown/HTML rendering.
    paragraphs = re.split(r"\n[ \t]*\n", body.replace("\r\n", "\n"))
    return "".join(f"<p>{esc(p)}</p>" for p in paragraphs if p.strip())


def write_reader(output, head, chapters):
    output.mkdir(parents=True, exist_ok=False)
    listing = []
    index = []
    for i, chapter in enumerate(chapters, 1):
        listing.append(f'<li><a href="{esc(chapter.filename)}">{esc(chapter.title)}</a>'
                       f'<div class="meta">{esc(chapter.app_id)}</div></li>')
        index.append({"number": i, "app_id": chapter.app_id, "app_chapter": chapter.ordinal,
                      "title": chapter.title, "acceptance_commit": chapter.commit,
                      "page": chapter.filename})
        previous = (f'<a rel="prev" href="{esc(chapters[i-2].filename)}">← Previous chapter</a>'
                    if i > 1 else '<a href="index.html">Contents</a>')
        following = (f'<a rel="next" href="{esc(chapters[i].filename)}">Next chapter →</a>'
                     if i < len(chapters) else '<a href="index.html">Back to contents</a>')
        body = (f'<header><a href="index.html">The PocketOS Chronicles</a>'
                f'<p class="meta">Chapter {i} · {esc(chapter.app_id)}</p>'
                f'<h1>{esc(chapter.title)}</h1></header>'
                f'<article>{prose_html(chapter.body)}</article>'
                f'<nav aria-label="Chapter navigation">{previous}{following}</nav>')
        (output / chapter.filename).write_text(page(chapter.title, body, head), encoding="utf-8")
    contents = ('<header><h1>The PocketOS Chronicles</h1>'
                '<p>Come for the apps. Stay for the story.</p></header>')
    contents += ('<h2>Chapters</h2><ol>' + "".join(listing) + "</ol>" if listing else
                 '<p>No accepted chapters in this snapshot yet. The story is waiting to begin.</p>')
    (output / "index.html").write_text(page("Contents", contents, head), encoding="utf-8")
    (output / "index.json").write_text(json.dumps({"schema": 1, "source_commit": head,
        "reading_order": "first-parent commit order; app ID for same-commit ties",
        "chapters": index}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="HEAD", help="Git commit/ref to read")
    parser.add_argument("--output", type=Path, default=Path("chronicles"))
    args = parser.parse_args()
    try:
        if args.output.exists() or args.output.is_symlink():
            raise ValueError("Output directory exists; choose a fresh path")
        head, chapters = collect(ROOT, args.ref)
        write_reader(args.output, head, chapters)
        print(f"Generated {len(chapters)} chapters at {args.output / 'index.html'}")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Chronicles build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
