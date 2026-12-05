import unittest

from scripts.rewrite_preview_links import preview_url, rewrite_html


BASE = "https://chechia.net/pr-preview/pr-49/"


class PreviewLinkTests(unittest.TestCase):
    def test_internal_urls_keep_preview_and_query_fragment(self):
        for original in (
            "/resume/Che_Chia_Chang_CV.pdf?download=1#page=2",
            "https://chechia.net/resume/Che_Chia_Chang_CV.pdf?download=1#page=2",
            "//chechia.net/resume/Che_Chia_Chang_CV.pdf?download=1#page=2",
        ):
            self.assertEqual(preview_url(original, BASE), BASE + "resume/Che_Chia_Chang_CV.pdf?download=1#page=2")

    def test_external_relative_and_fragment_links_are_unchanged(self):
        for url in ("https://github.com/chechiachang", "mailto:test@example.com", "#skills", "../slides/", "//example.com/resume/"):
            self.assertEqual(preview_url(url, BASE), url)

    def test_preview_urls_are_not_prefixed_twice(self):
        for url in (BASE + "resume/", "/pr-preview/pr-49/resume/"):
            self.assertEqual(preview_url(url, BASE), url)

    def test_only_navigation_attributes_change(self):
        source = '''<!doctype html>
<link rel="canonical" href="https://chechia.net/resume/">
<script>const example = '<a href="/resume/">';</script>
<a data-href="/unchanged/" href='/resume/?a=1&amp;b=2' download>PDF</a>
<area href=/slides/ />'''
        expected = source.replace("href='/resume/?a=1&amp;b=2'", 'href="' + BASE + 'resume/?a=1&amp;b=2"').replace("href=/slides/", 'href="' + BASE + 'slides/"')
        self.assertEqual(rewrite_html(source, BASE), expected)
        self.assertEqual(rewrite_html(expected, BASE), expected)


if __name__ == "__main__":
    unittest.main()
