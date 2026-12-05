init:
	git submodule update --init --remote

title:
	if [ -z $${TITLE} ]; then echo 'TITLE env is required.' && exit 1; fi

DATE := $(shell date +%Y-%m-%d)

talk: title
	hugo new --kind talk content/zh-hant/talk/$(DATE)-$${TITLE}

project: title
	hugo new --kind project content/zh-hant/project/$(DATE)-$${TITLE}

post: title
	hugo new --kind post content/zh-hant/post/$(DATE)-$${TITLE}.md

slides: title
	hugo new --kind slides content/zh-hant/slides/$(DATE) $${TITLE}

dev: prepare-content
	hugo server --contentDir ./tmp/hugo-content --disableFastRender --bind 0.0.0.0 --port 1313

.PHONY: resume
resume:
	mkdir -p tmp
	UV_CACHE_DIR="$(CURDIR)/tmp/uv-cache" TMPDIR="$(CURDIR)/tmp" uv run --no-project --python 3.13 --with 'rendercv[full]==2.8' python scripts/render_resume.py

prod: prepare-content
	git restore docs
	hugo server --contentDir ./tmp/hugo-content --disableFastRender -e production --bind 0.0.0.0 --port 1313


.PHONY: hugo publish

hugo: prepare-content
	hugo --contentDir ./tmp/hugo-content

clean:
	rm -rf docs/*

cname:
	echo "chechia.net" > docs/CNAME

publish: clean cname hugo
	cd docs; git add . && git commit -m "Generate from src" && git push origin master

.PHONY: prepare-content
prepare-content:
	python3 scripts/prepare_hugo_content.py
