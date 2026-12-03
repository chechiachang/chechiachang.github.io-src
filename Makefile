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

dev:
	hugo server --disableFastRender --bind 0.0.0.0 --port 1313

.PHONY: resume
resume:
	mkdir -p tmp/resume static/resume
	uvx --python 3.13 --from 'rendercv[full]==2.8' rendercv render data/resume/cv.yaml --output-folder ../../tmp/resume --dont-generate-markdown --dont-generate-png
	cp tmp/resume/Che_Chia_Chang_CV.pdf static/resume/Che_Chia_Chang_CV.pdf

prod:
	git restore docs
	hugo server --disableFastRender -e production --bind 0.0.0.0 --port 1313


.PHONY: hugo publish

hugo:
	hugo

clean:
	rm -rf docs/*

cname:
	echo "chechia.net" > docs/CNAME

publish: clean cname hugo
	cd docs; git add . && git commit -m "Generate from src" && git push origin master
