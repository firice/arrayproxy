.PHONY: lint fmt run build-image docker deploy docker-test clean zip rename

PY ?= python3
OWNER ?= firice
REPO ?= arrayproxy
RUFF ?= ruff

lint:
	$(RUFF) check .
	$(RUFF) format --check .

fmt:
	$(RUFF) check --fix --unsafe-fixes .
	$(RUFF) format .

run:
	$(PY) -m arrayproxy

build-image:
	docker build -t arrayproxy:dev .

docker:
	docker compose up -d

deploy:
	docker compose pull && docker compose up -d

docker-test:
	docker build -t arrayproxy:test .
	docker run --rm arrayproxy:test --version
	docker run --rm --entrypoint $(PY) arrayproxy:test -c 'import arrayproxy, arrayproxy.wire as w; assert w.HEADER_LEN == 16; print("ok")'

rename:
	@sh scripts/init-repo.sh $(OWNER) $(REPO)

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
	rm -rf .ruff_cache dist *.egg-info
