# 🚀 Quick Start - Face Extractor API

## Szybkie uruchomienie (3 kroki)

### 1. Uruchom aplikację
```bash
docker-compose up --build
```

Poczekaj aż zobaczysz:
```
face-extractor-api  | INFO:     Application startup complete.
```

### 2. Otwórz przeglądarkę
Przejdź do: http://localhost:8000/docs

### 3. Przetestuj API
W interfejsie Swagger:
1. Kliknij na endpoint `POST /detect-faces`
2. Kliknij "Try it out"
3. Wybierz plik wideo MP4
4. Kliknij "Execute"
5. Zobacz wyniki w sekcji "Response body"

## 📝 Przykład z curl

```bash
curl -X POST "http://localhost:8000/detect-faces?frame_skip=30" \
  -F "file=@twoj_film.mp4" \
  -H "accept: application/json"
```

## 🐍 Przykład z Python

```python
import requests

with open("twoj_film.mp4", "rb") as f:
    response = requests.post(
        "http://localhost:8000/detect-faces",
        files={"file": ("video.mp4", f, "video/mp4")},
        params={"frame_skip": 30}
    )
    
result = response.json()
print(f"Wykryto {result['faces_detected']} twarzy!")

for url in result['face_urls']:
    print(f"http://localhost:8000{url}")
```

## 🖼️ Przeglądanie wykrytych twarzy

Po przetworzeniu filmu, otwórz URLe w przeglądarce:
```
http://localhost:8000/faces/{video_id}/face_{hash}.jpg
```

## 🛑 Zatrzymanie aplikacji

```bash
docker-compose down
```

## 💡 Przydatne komendy

```bash
# Logi aplikacji
docker-compose logs -f

# Status
docker-compose ps

# Restart
docker-compose restart

# Usuń stare twarze
rm -rf faces/*
```

## ⚙️ Parametry

- `frame_skip=30` (domyślnie) - Analizuj co 30-tą klatkę (~1 sek przy 30fps)
- `frame_skip=10` - Więcej wykryć, wolniejsze
- `frame_skip=60` - Mniej wykryć, szybsze

## 🎯 Wskazówki

- **Format wideo**: MP4, AVI, MOV (wszystkie wspierane przez OpenCV)
- **Jakość wykrywania**: Najlepsze wyniki dla frontujących twarzy z dobrym oświetleniem
- **Wydajność**: Im mniejszy `frame_skip`, tym więcej twarzy wykryje, ale dłużej trwa
- **Pamięć**: Twarze są zapisywane w `./faces/` - pamiętaj o czyszczeniu

## 📚 Więcej informacji

Zobacz pełną dokumentację w [README.md](README.md)



