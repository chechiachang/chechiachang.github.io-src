"""Keep same-site HTML navigation inside a PR preview; never modify PDFs."""

import argparse
import html
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


def preview_url(url, base_url):
    base, target = urlsplit(base_url), urlsplit(url)
    if target.netloc:
        if target.hostname != base.hostname or target.scheme not in ("", "http", "https"):
            return url
    elif target.scheme or not target.path.startswith("/"):
        return url
    if target.path.startswith("/pr-preview/"):
        return url
    path = base.path.rstrip("/") + "/" + target.path.lstrip("/")
    return urlunsplit((base.scheme, base.netloc, path, target.query, target.fragment))


class PreviewLinks(HTMLParser):
    def __init__(self, source, base_url):
        super().__init__(convert_charrefs=False)
        self.source, self.base_url = source, base_url
        self.offsets = [0]
        for line in source.splitlines(keepends=True):
            self.offsets.append(self.offsets[-1] + len(line))
        self.replacements = []

    def handle_starttag(self, tag, attrs):
        if tag not in ("a", "area"):
            return
        original = self.get_starttag_text()

        def replace(match):
            url = html.unescape(next(value for value in match.groups()[1:] if value is not None))
            rewritten = preview_url(url, self.base_url)
            if rewritten == url:
                return match.group(0)
            return match.group(1) + '"' + html.escape(rewritten, quote=True) + '"'

        rewritten = re.sub(
            r'''(?<![\w:-])(href\s*=\s*)(?:"([^"]*)"|'([^']*)'|([^\s>]+))''',
            replace, original, flags=re.I,
        )
        if rewritten != original:
            line, column = self.getpos()
            start = self.offsets[line - 1] + column
            self.replacements.append((start, start + len(original), rewritten))

    handle_startendtag = handle_starttag


def rewrite_html(source, base_url):
    parser = PreviewLinks(source, base_url)
    parser.feed(source)
    parser.close()
    for start, end, replacement in reversed(parser.replacements):
        source = source[:start] + replacement + source[end:]
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-dir", type=Path, required=True)
    parser.add_argument("--base-url", required=True)
    args = parser.parse_args()
    base = urlsplit(args.base_url)
    if base.scheme != "https" or not base.netloc or not base.path.startswith("/pr-preview/pr-"):
        parser.error("base URL must be an HTTPS PR preview URL")
    files = list(args.site_dir.rglob("*.html"))
    if not files:
        parser.error("site directory contains no generated HTML")
    changed = 0
    for path in files:
        source = path.read_text(encoding="utf-8")
        rewritten = rewrite_html(source, args.base_url)
        if rewritten != source:
            path.write_text(rewritten, encoding="utf-8")
            changed += 1
    print(f"Rewrote same-site links in {changed} preview HTML files.")


if __name__ == "__main__":
    main()
