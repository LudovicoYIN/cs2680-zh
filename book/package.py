"""Package the reading edition, keeping the exercises runnable offline."""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

BOOK = Path(__file__).resolve().parent
ROOT = BOOK.parent
LAB = ROOT / "coursework/assignments/01-mads-lens"
REVISION = os.environ.get("COURSEBOOK_REVISION", "main")
REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "LudovicoYIN/cs2680-zh")
ARCHIVE_URL = f"https://github.com/{REPOSITORY}/blob/{REVISION}/"
LINK = re.compile(r"\]\(([^)]+)\)")


def offline_article(content):
    """Use the local reader style and retain the chapter return links."""
    content = re.sub(r'<link\b[^>]*>|<script\b[^>]*src="https:[^>]*></script>', '', content)
    content = re.sub(r'<nav\b[^>]*class="navbar [^>]*>.*?</nav>', '', content, count=1, flags=re.S)
    content = content.replace('href="../readings.html"', 'href="../../book/guide/index.html"')
    content = re.sub(r'href="\.\./(computing/[\w-]+|discussion|policy|project)\.html',
                     r'href="https://cs2680.seas.harvard.edu/\1', content)
    return content.replace('</head>', """<link rel="stylesheet" href="../../book/reader/reader.css">
<style>
body{max-width:1050px;margin:auto;padding:1rem;overflow-wrap:anywhere}
nav{position:static;max-height:none}
.reading-subtitle,.reading-also{display:block;color:var(--sub)}
table{table-layout:fixed}
@media(max-width:640px){
  table,tbody,tr,td{display:block;width:100%!important}
  thead{position:absolute;clip-path:inset(50%)}
  tr{margin-bottom:1rem}
}
</style></head>""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--release-source", action="store_true",
                        help="export a buildable textbook source tree with official links for the slides")
    parser.add_argument("--pdf", type=Path, help="include the matching full-volume PDF")
    args = parser.parse_args()
    if args.pdf and args.release_source:
        parser.error("--pdf is for the reading edition only")
    output = args.output.resolve()
    files = set()
    for pattern in ("README.md", "guide/README.md", "chapter-*/README.md",
                    "study/README.md", "atlas/README.md", "tryout/README.md", "chapter-*/assets/*",
                    "practice/*.py", "studio/*.py", "studio/*.jsonl", "studio/*.json", "studio/*.ipynb", "reader/*.json", "build.cjs", "reader/*.cjs", "reader/*.js", "reader/*.css"):
        files.update(BOOK.glob(pattern))
    for directory in ("latency-exercise", "vendor"):
        files.update(p for p in (LAB / directory).iterdir() if p.is_file())

    workshop = BOOK / "chapter-01/workshop"
    for name in ("observe.py", "work.py", "reference.py", "report.css", "preview.html", "tree.html"):
        files.add(workshop / name)

    slides = ROOT / "doc/slides"
    if args.release_source:
        files.update(ROOT / name for name in (
            "README.md", "CONTRIBUTING.md", ".gitignore", ".github/workflows/coursebook.yml",
            "book/BUILD.md", "book/package.py", "book/print.cjs", "book/equations.py", "book/distribute.py", "book/assets/cover.webp"))
        files.update((BOOK / "tests").glob("test_*"))
    elif slides.is_dir():
        for section in ("readings", "notes", "assignments"):
            files.update((slides.parent / section).glob("*.html"))
        files.update(slides.glob("*.html"))
        files.update(p for p in (slides / "assets").rglob("*") if p.is_file() and not p.name.startswith("."))
        for name in ("slides.js", "course.css", "assignment-slides.css", "seas-logo.png"):
            files.add(slides.parent / "_template" / name)

    markdown = {}
    for doc in sorted(p for p in files if p.suffix == ".md"):
        def packaged_link(match):
            href = match[1]
            if href.startswith(("http://", "https://", "#")):
                return match[0]
            target = (doc.parent / href.partition("#")[0]).resolve()
            relative = target.relative_to(ROOT)
            if relative.parts[:2] == ("coursework", "lectures") and len(relative.parts) == 4:
                chapter = relative.parts[2][:2]
                return f"](../guide/README.md#lesson-{chapter})"
            if not target.is_file():
                raise FileNotFoundError(target)
            if "results" in relative.parts:
                files.add(target)
            if target in files:
                return match[0]
            fragment = href.partition("#")[2]
            return "](" + ARCHIVE_URL + relative.as_posix() + ("#" + fragment if fragment else "") + ")"

        content = doc.read_text(encoding="utf-8")
        if args.release_source:
            # Each numbered slide already has an adjacent link to the official PDF.
            content = re.sub(r"\[中文课件 · 第 [^\]]+\]\([^)]*/doc/slides/[^)]+\) · (?=\[原课)", "", content)
            content = re.sub(r"\[中文作业课件\]\([^)]*/doc/slides/([^/)]+)\.html\)",
                             r"[原课作业课件](https://cs2680.seas.harvard.edu/slides/\1.pdf)", content)
            if doc == BOOK / "guide/README.md":
                content = content.replace(
                    "[调度](../../doc/readings/nov-30.html) · [路由](../../doc/readings/dec-02.html)",
                    "[阅读](https://cs2680.seas.harvard.edu/readings/dec-02)")
                content = re.sub(r"\[中文题面\]\([^)]*/doc/assignments/assignment\d\.html\) · ", "", content)
                content = content.replace("[中文课件]", "[原课 PDF]")
                content = re.sub(r"\([^)]*/doc/slides/([^/)]+)\.html\)",
                                 r"(https://cs2680.seas.harvard.edu/slides/\1.pdf)", content)
                content = re.sub(r"\([^)]*/doc/(readings|notes)/([^/)]+)\.html\)",
                                 r"(https://cs2680.seas.harvard.edu/\1/\2)", content)
            if re.search(r"\]\([^)]*/doc/slides/", content):
                raise ValueError(f"Unmapped slide reference in {doc}")
        markdown[doc] = LINK.sub(packaged_link, content)

    output.parent.mkdir(parents=True, exist_ok=True)
    # Render the exact sources being shipped, including edition-specific links.
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        for file in sorted(files):
            relative = file.relative_to(ROOT)
            dest = stage / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            if file in markdown:
                dest.write_text(markdown[file], encoding="utf-8")
            elif relative.parts[:2] in (("doc", "readings"), ("doc", "notes"), ("doc", "assignments")):
                dest.write_text(offline_article(file.read_text(encoding="utf-8")), encoding="utf-8")
            else:
                shutil.copyfile(file, dest)
        if args.pdf:
            shutil.copyfile(args.pdf, stage / "CS2680-coursebook-zh.pdf")
        subprocess.run(["node", "book/build.cjs"], cwd=stage, check=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as folder:
            pending = Path(folder) / "course.zip"
            with ZipFile(pending, "w", compression=ZIP_DEFLATED) as archive:
                for file in sorted(stage.rglob("*")):
                    if file.is_file():
                        archive.write(file, file.relative_to(stage).as_posix())
            pending.replace(output)


if __name__ == "__main__":
    main()
