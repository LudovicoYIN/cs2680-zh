"""Check navigation in an extracted ZIP, including pages loaded via file://."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.ids = set()
        self.slides = 0
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "section":
            self.slides += 1
        for key in ("href", "src", "xlink:href"):
            if key in attrs:
                self.links.append((tag, attrs[key]))


def check(root):
    pages = {p: Page(p) for p in root.rglob("*.html")}
    errors = []
    for source, page in pages.items():
        for tag, href in page.links:
            url = urlsplit(href)
            if url.scheme in ("http", "https", "mailto", "data"):
                if tag in ("script", "img", "link") and url.scheme != "data":
                    errors.append((source, href))
                continue
            dest = (source.parent / unquote(url.path)).resolve() if url.path else source
            if root not in dest.parents or not dest.is_file():
                errors.append((source, href))
            elif url.fragment and dest in pages:
                fragment = unquote(url.fragment)
                number = re.fullmatch(r"page=(\d+)", fragment)
                if number and 1 <= int(number[1]) <= pages[dest].slides:
                    continue
                if fragment not in pages[dest].ids:
                    errors.append((source, href))
    guide = root / "book/guide/index.html"
    assert ("a", "book/guide/index.html") in pages[root / "index.html"].links
    pdf = root / "CS2680-coursebook-zh.pdf"
    if pdf.exists():
        assert ("a", "../../" + pdf.name) in pages[guide].links
    guide_html = guide.read_text(encoding="utf-8")
    for n in range(1, 25):
        chapter = f"chapter-{n:02}"
        anchor = f"lesson-{n:02}"
        row = re.search(f'<tr id="{anchor}">(.*?)</tr>', guide_html, re.S)
        assert row and f'../{chapter}/index.html' in row[1], anchor
        for item in re.findall(r'href="(\.\./\.\./doc/[^"]+)"', row[1]):
            article = (guide.parent / item).resolve()
            assert ("a", f"../../book/{chapter}/index.html") in pages[article].links, item
        assert ("a", f"../{chapter}/index.html") in pages[guide].links
        assert ("a", f"../guide/index.html#{anchor}") in pages[root / "book" / chapter / "index.html"].links
        assert "guide-" + anchor in pages[root / "book/print.html"].ids
    for n in range(1, 6):
        assert f"project-{n}" in pages[guide].ids
        assignment = root / f"doc/assignments/assignment{n}.html"
        if (root / "doc").exists():
            assert ("a", f"../../book/guide/index.html#project-{n}") in pages[assignment].links
        else:
            assert ("a", f"https://cs2680.seas.harvard.edu/assignments/assignment{n}") in pages[guide].links
    if errors:
        for source, href in errors[:20]:
            print(source.relative_to(root), href[:160])
        raise ValueError(f"{len(errors)} broken or network-dependent resources")
    print(f"Verified {len(pages)} pages, 24 chapters and 5 projects")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
