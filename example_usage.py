"""
Przykład użycia Face Extractor API w Pythonie.
"""
import requests
from pathlib import Path


def extract_faces_from_video(video_path: str, api_url: str = "http://localhost:8000") -> dict:
    """
    Wysyła film do API i otrzymuje URLe do wykrytych twarzy.
    
    Args:
        video_path: Ścieżka do pliku wideo
        api_url: URL bazowy API
        
    Returns:
        Słownik z wynikami lub None w przypadku błędu
    """
    endpoint = f"{api_url}/detect-faces"
    
    # Sprawdź czy plik istnieje
    if not Path(video_path).exists():
        print(f"Błąd: Plik {video_path} nie istnieje!")
        return None
    
    # Otwórz plik i wyślij do API
    try:
        with open(video_path, "rb") as video_file:
            files = {"file": (Path(video_path).name, video_file, "video/mp4")}
            params = {"frame_skip": 30}  # Analizuj co 30-tą klatkę
            
            print(f"Przesyłanie filmu: {video_path}")
            response = requests.post(endpoint, files=files, params=params)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Błąd API: {response.status_code}")
                print(response.text)
                return None
                
    except Exception as e:
        print(f"Błąd: {e}")
        return None


def download_face_image(face_url: str, api_url: str = "http://localhost:8000", output_dir: str = "downloaded_faces"):
    """
    Pobiera obraz twarzy z API i zapisuje lokalnie.
    
    Args:
        face_url: URL relatywny do obrazu (np. /faces/xxx/face_yyy.jpg)
        api_url: URL bazowy API
        output_dir: Katalog do zapisu obrazów
    """
    full_url = f"{api_url}{face_url}"
    
    # Utwórz katalog wyjściowy
    Path(output_dir).mkdir(exist_ok=True)
    
    # Pobierz obraz
    try:
        response = requests.get(full_url)
        if response.status_code == 200:
            # Wyciągnij nazwę pliku z URL
            filename = Path(face_url).name
            output_path = Path(output_dir) / filename
            
            # Zapisz obraz
            with open(output_path, "wb") as f:
                f.write(response.content)
            
            print(f"Zapisano: {output_path}")
            return str(output_path)
        else:
            print(f"Nie można pobrać obrazu: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"Błąd podczas pobierania: {e}")
        return None


def main():
    """Przykład użycia API."""
    
    # Konfiguracja
    API_URL = "http://localhost:8000"
    VIDEO_PATH = "twoj_film.mp4"  # Zmień na swoją ścieżkę
    
    print("=" * 60)
    print("Przykład użycia Face Extractor API")
    print("=" * 60)
    
    # 1. Wyślij film i wykryj twarze
    print("\n1. Wykrywanie twarzy w filmie...")
    result = extract_faces_from_video(VIDEO_PATH, API_URL)
    
    if result and result.get("success"):
        print(f"\n✓ Sukces!")
        print(f"  Video ID: {result['video_id']}")
        print(f"  Wykryte twarze: {result['faces_detected']}")
        
        if result['faces_detected'] > 0:
            print(f"\n2. Pobieranie wykrytych twarzy...")
            
            # 2. Pobierz wszystkie wykryte twarze
            for i, face_url in enumerate(result['face_urls'], 1):
                print(f"\n  Twarz {i}/{result['faces_detected']}:")
                print(f"    URL: {API_URL}{face_url}")
                
                # Opcjonalnie: pobierz obraz lokalnie
                downloaded_path = download_face_image(face_url, API_URL)
                if downloaded_path:
                    print(f"    Zapisano lokalnie: {downloaded_path}")
            
            print(f"\n✓ Wszystkie twarze przetworzone!")
            print(f"\nMożesz też przeglądać twarze bezpośrednio w przeglądarce:")
            for face_url in result['face_urls']:
                print(f"  {API_URL}{face_url}")
        else:
            print("\n⚠ Nie wykryto żadnych twarzy w filmie.")
    else:
        print("\n✗ Wystąpił błąd podczas przetwarzania filmu.")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()



