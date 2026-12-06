"""Builds armsempiregame.com in place: fills the marked blocks in public/*.html.

Run it from anywhere: python scripts/build.py
Running it twice changes nothing the second time.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aebuild import devlog, gallery, links, overlay, pages, sitemap
from aebuild.common import PUBLIC, ROOT, BuildError, has_block, replace_block, write_if_changed


def build():
    site_links = links.load()
    blocks = {}
    blocks.update(gallery.blocks(gallery.collect()))
    articles, devlog_blocks, has_devlog = devlog.build()
    blocks.update(devlog_blocks)
    blocks.update(overlay.build())
    flags = {"devlog": has_devlog}

    sources = {path: path.read_text(encoding="utf-8") for path in sorted(PUBLIC.rglob("*.html")) if path not in articles}
    sources.update(articles)

    changed = []
    indexable = []
    for path, page in sources.items():
        page = pages.apply_partials(page)
        for name, content in blocks.items():
            if has_block(page, name):
                page = replace_block(page, name, content)
        page = links.apply(page, site_links, flags)
        page = pages.finish(page)
        if write_if_changed(path, page):
            changed.append(path.relative_to(ROOT).as_posix())
        # An empty devlog is hidden everywhere on the site, so search engines should not get it either.
        if has_devlog or not path.is_relative_to(PUBLIC / "devlog"):
            indexable.append(page)
    if sitemap.write(sitemap.addresses(indexable)):
        changed.append(sitemap.PATH.relative_to(ROOT).as_posix())
    return changed


def main():
    try:
        changed = build()
    except BuildError as e:
        print(f"BUILD FAILED: {e}", file=sys.stderr)
        return 1
    print("Updated: " + ", ".join(changed) if changed else "Nothing to update.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
