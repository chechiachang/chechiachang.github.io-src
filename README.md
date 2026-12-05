Source Code of My Github Page
===

[https://chechia.net](https://chechia.net)

### Resume

Edit `data/resume/cv.yaml`; `/resume/` reads it directly.
Run `make resume` (requires `uv`) to refresh experience counts, tenure, and the PDF.
Closed roles include their end month; current-month time is excluded. Totals exclude overlaps and gaps.
Historical talk rows use `layout: compact` and `compact_date: Mon YYYY`; original dates and full titles remain in YAML.

### Hugo

Use Hugo 0.171.0, matching CI. PaperMod requires Hugo >=0.158.0.
Use `make hugo` / `make dev`; `make prepare-content` refreshes the build copy after raw content changes.

### PaperMod Theme for Hugo

https://github.com/adityatelange/hugo-PaperMod/wiki/Installation

```
git submodule add --depth=1 https://github.com/adityatelange/hugo-PaperMod.git themes/PaperMod
git submodule update --init --recursive

git submodule update --remote --merge
```

### Reveal Slides

https://github.com/joshed-io/reveal-hugo?tab=readme-ov-file#tutorial-add-a-revealjs-presentation-to-an-existing-hugo-site

```
hugo mod init github.com/chechiachang/chechiachang.github.io-src
hugo mod get github.com/joshed-io/reveal-hugo
```

### Bind google analysis

Google Analytics
- Add a new account
  - Filling form
  - Get Google Analytics tracking ID

Enable analytics by entering your Google Analytics tracking ID
```
# config/_default/config.toml
googleAnalytics = ""
```

### Bind google search

- go to google search console
- Add site https://chechia.net
  - Authorized by google analysis with google email account
- Submit https://chechia.net/sitemap.xml to console
- Wait for data processing

### Dependency updates

Hugo builds without npm. Export occasional diagrams as SVG from [Mermaid Live](https://mermaid.live/).
Dependabot groups workflow and theme updates. Keep security alerts enabled.
Update Hugo versions together in `.github/workflows/`; verify the site and slides before publishing.
