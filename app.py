"""
Aplikacja FastAPI do wykrywania twarzy w filmach wideo.
Przyjmuje pliki MP4, wykrywa twarze i zwraca URLe do zapisanych obrazów.
"""
import os
import uuid
from pathlib import Path
from typing import List

import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

# Inicjalizacja aplikacji FastAPI
app = FastAPI(
    title="Face Extractor API",
    description="API do wykrywania i ekstrakcji twarzy z filmów wideo",
    version="1.0.0"
)

# Konfiguracja katalogów
UPLOAD_DIR = Path("uploads")
FACES_DIR = Path("faces")
UPLOAD_DIR.mkdir(exist_ok=True)
FACES_DIR.mkdir(exist_ok=True)

# Montowanie katalogu z twarzami jako static files
app.mount("/faces", StaticFiles(directory=str(FACES_DIR)), name="faces")


class FaceDetector:
    """Klasa do wykrywania twarzy w wideo używając OpenCV."""
    
    def __init__(self):
        """Inicjalizacja detektora twarzy z wykorzystaniem Haar Cascade."""
        # Ścieżka do pretrenowanego modelu Haar Cascade
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if self.face_cascade.empty():
            raise RuntimeError("Nie można załadować klasyfikatora Haar Cascade")
    
    def extract_faces_from_video(
        self, 
        video_path: str, 
        output_dir: Path,
        frame_skip: int = 30,
        min_face_size: tuple = (50, 50)
    ) -> List[str]:
        """
        Ekstraktuje twarze z filmu wideo.
        
        Args:
            video_path: Ścieżka do pliku wideo
            output_dir: Katalog wyjściowy dla obrazów twarzy
            frame_skip: Co ile klatek analizować (domyślnie co 30)
            min_face_size: Minimalny rozmiar twarzy do wykrycia
            
        Returns:
            Lista ścieżek do zapisanych obrazów twarzy
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Nie można otworzyć pliku wideo: {video_path}")
        
        face_images = []
        frame_count = 0
        saved_faces = 0
        
        # Zbiór do śledzenia unikalnych twarzy (proste deduplikowanie)
        seen_faces = set()
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                # Analizuj tylko co N-tą klatkę dla wydajności
                if frame_count % frame_skip == 0:
                    # Konwersja do skali szarości dla detekcji
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    
                    # Wykrywanie twarzy
                    faces = self.face_cascade.detectMultiScale(
                        gray,
                        scaleFactor=1.1,
                        minNeighbors=5,
                        minSize=min_face_size,
                        flags=cv2.CASCADE_SCALE_IMAGE
                    )
                    
                    # Zapisz każdą wykrytą twarz
                    for (x, y, w, h) in faces:
                        # Proste deduplikowanie - sprawdź czy podobna twarz już została zapisana
                        face_key = (frame_count // frame_skip, x // 20, y // 20, w // 20, h // 20)
                        
                        if face_key not in seen_faces:
                            seen_faces.add(face_key)
                            
                            # Wytnij twarz z dodatkowym marginesem
                            margin = 20
                            y1 = max(0, y - margin)
                            y2 = min(frame.shape[0], y + h + margin)
                            x1 = max(0, x - margin)
                            x2 = min(frame.shape[1], x + w + margin)
                            
                            face_img = frame[y1:y2, x1:x2]
                            
                            # Generuj unikalną nazwę pliku
                            face_filename = f"face_{uuid.uuid4().hex}.jpg"
                            face_path = output_dir / face_filename
                            
                            # Zapisz obraz twarzy
                            cv2.imwrite(str(face_path), face_img)
                            face_images.append(face_filename)
                            saved_faces += 1
                
                frame_count += 1
        
        finally:
            cap.release()
        
        return face_images


# Inicjalizacja detektora twarzy
face_detector = FaceDetector()


@app.get("/")
async def root():
    """Endpoint główny z informacją o API."""
    return {
        "message": "Face Extractor API",
        "version": "1.0.0",
        "endpoints": {
            "/detect-faces": "POST - Wykryj twarze w filmie wideo",
            "/docs": "GET - Dokumentacja API (Swagger)",
            "/faces/{filename}": "GET - Pobierz obraz twarzy"
        }
    }


@app.post("/detect-faces")
async def detect_faces(
    file: UploadFile = File(...),
    frame_skip: int = 30
):
    """
    Wykrywa twarze w przesłanym filmie wideo.
    
    Args:
        file: Plik wideo MP4
        frame_skip: Co ile klatek analizować (domyślnie 30 - ~1 sekunda przy 30fps)
        
    Returns:
        JSON z listą URLi do wykrytych twarzy
    """
    # Walidacja typu pliku
    if not file.content_type or not file.content_type.startswith("video/"):
        raise HTTPException(
            status_code=400,
            detail="Plik musi być w formacie wideo (np. MP4)"
        )
    
    # Generuj unikalną nazwę dla przesłanego pliku
    video_id = uuid.uuid4().hex
    video_filename = f"{video_id}.mp4"
    video_path = UPLOAD_DIR / video_filename
    
    # Stwórz dedykowany katalog dla twarzy z tego wideo
    video_faces_dir = FACES_DIR / video_id
    video_faces_dir.mkdir(exist_ok=True)
    
    try:
        # Zapisz przesłany plik
        content = await file.read()
        with open(video_path, "wb") as f:
            f.write(content)
        
        # Wykryj twarze w wideo
        face_filenames = face_detector.extract_faces_from_video(
            str(video_path),
            video_faces_dir,
            frame_skip=frame_skip
        )
        
        # Generuj URLe do obrazów
        base_url = "/faces"
        face_urls = [f"{base_url}/{video_id}/{filename}" for filename in face_filenames]
        
        return JSONResponse(content={
            "success": True,
            "video_id": video_id,
            "faces_detected": len(face_urls),
            "face_urls": face_urls,
            "message": f"Wykryto {len(face_urls)} twarzy w filmie"
        })
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Błąd podczas przetwarzania wideo: {str(e)}"
        )
    
    finally:
        # Opcjonalnie: usuń plik wideo po przetworzeniu (zaoszczędź miejsce)
        if video_path.exists():
            video_path.unlink()


@app.get("/health")
async def health_check():
    """Endpoint do sprawdzania stanu aplikacji."""
    return {
        "status": "healthy",
        "detector": "loaded"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)



