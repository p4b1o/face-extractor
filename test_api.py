"""
Skrypt testowy do weryfikacji działania Face Extractor API.
Użycie: python test_api.py <ścieżka_do_filmu.mp4>
"""
import sys
import requests
from pathlib import Path


def test_api(video_path: str, api_url: str = "http://localhost:8000"):
    """
    Testuje API wykrywania twarzy.
    
    Args:
        video_path: Ścieżka do pliku wideo
        api_url: URL bazowy API
    """
    video_file = Path(video_path)
    
    if not video_file.exists():
        print(f"❌ Błąd: Plik {video_path} nie istnieje!")
        return False
    
    print(f"🎬 Testowanie API z plikiem: {video_file.name}")
    print(f"📡 URL API: {api_url}")
    print("-" * 60)
    
    # Test 1: Sprawdź czy API działa
    print("\n1️⃣ Sprawdzanie stanu API...")
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ API działa poprawnie")
            print(f"   Odpowiedź: {response.json()}")
        else:
            print(f"❌ API zwróciło kod: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Nie można połączyć się z API: {e}")
        print("   Upewnij się, że kontener Docker działa: docker-compose up")
        return False
    
    # Test 2: Prześlij film i wykryj twarze
    print("\n2️⃣ Przesyłanie filmu i wykrywanie twarzy...")
    print(f"   (To może potrwać kilka sekund w zależności od długości filmu)")
    
    try:
        with open(video_file, "rb") as f:
            files = {"file": (video_file.name, f, "video/mp4")}
            params = {"frame_skip": 30}
            
            response = requests.post(
                f"{api_url}/detect-faces",
                files=files,
                params=params,
                timeout=300  # 5 minut timeout dla długich filmów
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Przetwarzanie zakończone pomyślnie!")
                print(f"\n📊 Wyniki:")
                print(f"   • Video ID: {result['video_id']}")
                print(f"   • Wykryte twarze: {result['faces_detected']}")
                
                if result['faces_detected'] > 0:
                    print(f"\n🖼️  URLe do wykrytych twarzy:")
                    for i, url in enumerate(result['face_urls'], 1):
                        full_url = f"{api_url}{url}"
                        print(f"   {i}. {full_url}")
                    
                    # Test 3: Sprawdź dostępność pierwszego obrazu
                    print(f"\n3️⃣ Sprawdzanie dostępności obrazów...")
                    first_image_url = f"{api_url}{result['face_urls'][0]}"
                    img_response = requests.get(first_image_url, timeout=10)
                    
                    if img_response.status_code == 200:
                        print(f"✅ Obrazy są dostępne pod podanymi URLami")
                        print(f"   Przykładowy obraz: {first_image_url}")
                    else:
                        print(f"❌ Nie można pobrać obrazu: {img_response.status_code}")
                else:
                    print("\n⚠️  Nie wykryto żadnych twarzy w filmie.")
                    print("   Możliwe przyczyny:")
                    print("   • Film nie zawiera widocznych twarzy")
                    print("   • Twarze są zbyt małe lub niewyraźne")
                    print("   • Spróbuj zmniejszyć parametr frame_skip")
                
                return True
            else:
                print(f"❌ Błąd podczas przetwarzania: {response.status_code}")
                print(f"   Szczegóły: {response.text}")
                return False
                
    except requests.exceptions.Timeout:
        print("❌ Przekroczono czas oczekiwania na odpowiedź")
        print("   Film może być zbyt długi lub serwer jest przeciążony")
        return False
    except Exception as e:
        print(f"❌ Wystąpił błąd: {e}")
        return False


def main():
    """Główna funkcja skryptu."""
    print("=" * 60)
    print("🎭 Face Extractor API - Test")
    print("=" * 60)
    
    if len(sys.argv) < 2:
        print("\n❌ Błąd: Brak ścieżki do pliku wideo")
        print(f"\nUżycie: python {sys.argv[0]} <ścieżka_do_filmu.mp4>")
        print(f"\nPrzykład: python {sys.argv[0]} test_video.mp4")
        sys.exit(1)
    
    video_path = sys.argv[1]
    success = test_api(video_path)
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Test zakończony pomyślnie!")
    else:
        print("❌ Test zakończony niepowodzeniem")
    print("=" * 60)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()



