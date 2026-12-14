IMAGE = livraria-hexagonal:latest
CONTAINER = livraria-hexagonal
VOLUME = livraria-hexagonal-data

.PHONY: build up down logs test

build:
	@docker build -t $(IMAGE) .

# O banco fica em um volume: os dados sobrevivem ao `make down`.
up: build
	@docker run -d --name $(CONTAINER) -p 8000:8000 -v $(VOLUME):/code/data $(IMAGE)
	@echo "API em http://localhost:8000/docs"

down:
	@docker rm -f $(CONTAINER)

logs:
	@docker logs -f $(CONTAINER)

test: build
	@docker run --rm $(IMAGE) pytest -v -p no:cacheprovider
