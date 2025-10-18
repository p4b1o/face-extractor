# Face Extractor API

Aplikacja do wykrywania i ekstrakcji twarzy z filmów wideo. Działa jako API REST w kontenerze Docker.

## 🎯 Funkcjonalność

- Przyjmuje pliki wideo w formacie MP4
- Wykrywa twarze w filmach używając OpenCV (Haar Cascade)
- Zapisuje znalezione twarze jako osobne obrazy JPG
- Zwraca JSON z URLami do wykrytych twarzy
- Obsługuje serwowanie statycznych plików (obrazów twarzy)

## 🚀 Uruchomienie

### Wymagania
- Docker
- Docker Compose

### Szybki start

1. **Zbuduj i uruchom kontener:**
```bash
docker-compose up --build
```

2. **Aplikacja będzie dostępna pod adresem:**
```
http://localhost:8000
```

3. **Dokumentacja API (Swagger):**
```
http://localhost:8000/docs
```

## 📡 API Endpoints

### `GET /`
Informacje o API i dostępnych endpointach.

**Odpowiedź:**
```json
{
  "message": "Face Extractor API",
  "version": "1.0.0",
  "endpoints": {
    "/detect-faces": "POST - Wykryj twarze w filmie wideo",
    "/docs": "GET - Dokumentacja API (Swagger)",
    "/faces/{filename}": "GET - Pobierz obraz twarzy"
  }
}
```

### `POST /detect-faces`
Wykrywa twarze w przesłanym filmie wideo.

**Parametry:**
- `file` (form-data, required): Plik wideo MP4
- `frame_skip` (query, optional): Co ile klatek analizować (domyślnie 30)

**Przykładowe użycie z curl:**
```bash
curl -X POST "http://localhost:8000/detect-faces?frame_skip=30" \
  -F "file=@twoj_film.mp4" \
  -H "accept: application/json"
```

**Przykładowa odpowiedź:**
```json
{
  "success": true,
  "video_id": "a1b2c3d4e5f6...",
  "faces_detected": 5,
  "face_urls": [
    "/faces/a1b2c3d4e5f6.../face_abc123.jpg",
    "/faces/a1b2c3d4e5f6.../face_def456.jpg",
    "/faces/a1b2c3d4e5f6.../face_ghi789.jpg",
    "/faces/a1b2c3d4e5f6.../face_jkl012.jpg",
    "/faces/a1b2c3d4e5f6.../face_mno345.jpg"
  ],
  "message": "Wykryto 5 twarzy w filmie"
}
```

### `GET /faces/{video_id}/{filename}`
Pobiera obraz wykrytej twarzy.

**Przykład:**
```
http://localhost:8000/faces/a1b2c3d4e5f6.../face_abc123.jpg
```

### `GET /health`
Sprawdzenie stanu aplikacji.

**Odpowiedź:**
```json
{
  "status": "healthy",
  "detector": "loaded"
}
```

## 🐍 Testowanie z Python

Przykładowy skrypt do testowania API:

```python
import requests

# URL API
api_url = "http://localhost:8000/detect-faces"

# Ścieżka do pliku wideo
video_path = "twoj_film.mp4"

# Wyślij request
with open(video_path, "rb") as video_file:
    files = {"file": ("video.mp4", video_file, "video/mp4")}
    params = {"frame_skip": 30}
    
    response = requests.post(api_url, files=files, params=params)
    
    if response.status_code == 200:
        result = response.json()
        print(f"Sukces! Wykryto {result['faces_detected']} twarzy")
        print(f"URLe do twarzy:")
        for url in result['face_urls']:
            print(f"  - http://localhost:8000{url}")
    else:
        print(f"Błąd: {response.status_code}")
        print(response.text)
```

## ⚙️ Konfiguracja

### Parametry detekcji

Możesz dostosować parametr `frame_skip` w zapytaniu POST:
- **frame_skip=30** (domyślnie): Analizuje co 30-tą klatkę (~1 sekunda przy 30fps)
- **frame_skip=10**: Częstsza analiza, więcej wykrytych twarzy, wolniejsze przetwarzanie
- **frame_skip=60**: Rzadsza analiza, szybsze przetwarzanie

### Wolumeny Docker

W `docker-compose.yml` katalog `faces/` jest montowany jako wolumen, dzięki czemu:
- Wykryte twarze są zachowane nawet po restarcie kontenera
- Możesz łatwo uzyskać dostęp do obrazów z systemu hosta

## 📁 Struktura projektu

```
face-extractor/
├── app.py                 # Główna aplikacja FastAPI
├── requirements.txt       # Zależności Python
├── Dockerfile            # Definicja obrazu Docker
├── docker-compose.yml    # Konfiguracja Docker Compose
├── README.md            # Dokumentacja
├── .gitignore          # Ignorowane pliki Git
├── .dockerignore       # Ignorowane pliki Docker
├── uploads/            # Tymczasowe pliki wideo (tworzone automatycznie)
└── faces/              # Wykryte twarze (tworzone automatycznie)
    └── {video_id}/     # Podkatalog dla każdego wideo
        ├── face_xxx.jpg
        ├── face_yyy.jpg
        └── ...
```

## 🛠️ Rozwój i modyfikacje

### Uruchomienie w trybie deweloperskim

Jeśli chcesz pracować nad kodem lokalnie bez rebuildu kontenera:

```bash
# Zainstaluj zależności
pip install -r requirements.txt

# Uruchom aplikację
python app.py
```

lub

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### Zatrzymanie aplikacji

```bash
docker-compose down
```

### Wyczyszczenie danych

```bash
# Usuń zapisane twarze
rm -rf faces/*

# Usuń kontenery i obrazy
docker-compose down --rmi all -v
```

## 🔧 Technologie

- **FastAPI**: Nowoczesny framework do budowania API
- **OpenCV**: Biblioteka do przetwarzania obrazu i wideo
- **Haar Cascade**: Algorytm detekcji twarzy
- **Uvicorn**: Serwer ASGI
- **Docker**: Konteneryzacja aplikacji

## 📝 Uwagi

- Aplikacja automatycznie usuwa przesłane pliki wideo po przetworzeniu (aby zaoszczędzić miejsce)
- Wykryte twarze są zapisywane z marginesem 20px wokół wykrytego obszaru
- Prosty mechanizm deduplikacji zapobiega zapisywaniu identycznych twarzy z kolejnych klatek
- Minimalny rozmiar wykrywanej twarzy to 50x50 pikseli

## 🐛 Rozwiązywanie problemów

### Kontener nie startuje
```bash
# Sprawdź logi
docker-compose logs -f
```

### Błędy z OpenCV
Upewnij się, że zainstalowane są wszystkie zależności systemowe (już zawarte w Dockerfile).

### Brak wykrytych twarzy
- Spróbuj zmniejszyć wartość `frame_skip` dla częstszej analizy
- Upewnij się, że twarze w filmie są dobrze widoczne (frontalnie, odpowiednie oświetlenie)

## 📄 Licencja

MIT



