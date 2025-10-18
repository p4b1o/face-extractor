.PHONY: help build up down restart logs clean test

# Domyślna komenda
help:
	@echo "Face Extractor API - Dostępne komendy:"
	@echo ""
	@echo "  make build     - Zbuduj obraz Docker"
	@echo "  make up        - Uruchom aplikację"
	@echo "  make down      - Zatrzymaj aplikację"
	@echo "  make restart   - Restart aplikacji"
	@echo "  make logs      - Pokaż logi"
	@echo "  make clean     - Wyczyść dane (faces, uploads)"
	@echo "  make clean-all - Wyczyść wszystko (wraz z obrazami Docker)"
	@echo "  make test      - Uruchom testy (wymaga pliku test_video.mp4)"
	@echo "  make shell     - Otwórz shell w kontenerze"
	@echo ""

# Zbuduj obraz Docker
build:
	docker-compose build

# Uruchom aplikację
up:
	docker-compose up -d
	@echo ""
	@echo "✓ Aplikacja uruchomiona!"
	@echo "  API: http://localhost:8000"
	@echo "  Docs: http://localhost:8000/docs"
	@echo ""

# Zatrzymaj aplikację
down:
	docker-compose down

# Restart aplikacji
restart: down up

# Pokaż logi
logs:
	docker-compose logs -f

# Wyczyść zapisane twarze i uploady
clean:
	rm -rf faces/*
	rm -rf uploads/*
	@echo "✓ Wyczyszczono katalogi faces/ i uploads/"

# Wyczyść wszystko wraz z obrazami Docker
clean-all: down
	rm -rf faces/*
	rm -rf uploads/*
	docker-compose down --rmi all -v
	@echo "✓ Wyczyszczono wszystko"

# Uruchom test (wymaga pliku test_video.mp4)
test:
	@if [ -f "test_video.mp4" ]; then \
		python test_api.py test_video.mp4; \
	else \
		echo "Błąd: Brak pliku test_video.mp4"; \
		echo "Umieść plik testowy jako test_video.mp4 i uruchom ponownie."; \
	fi

# Otwórz shell w kontenerze
shell:
	docker-compose exec face-extractor /bin/bash

# Status aplikacji
status:
	@docker-compose ps
	@echo ""
	@curl -s http://localhost:8000/health | python -m json.tool || echo "Aplikacja nie odpowiada"



