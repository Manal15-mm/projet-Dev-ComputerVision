from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import os
import tempfile
from collections import Counter

from .. import models, schemas
from ..database import get_db
from ..ml_service import MLService

router = APIRouter(tags=["Predictions"])
ml = MLService()


def _get_user_flexible(
    authorization: Optional[str] = Header(None),
    x_api_key: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    # 1) Essayer API Key
    if x_api_key:
        u = db.query(models.User).filter_by(api_key=x_api_key).first()
        if u:
            return u
    # 2) Essayer JWT (header Authorization: Bearer xxx)
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1].strip()
        try:
            from jose import jwt
            from ..config import settings
            payload = jwt.decode(
                token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
            )
            email = payload.get("sub")
            if email:
                u = db.query(models.User).filter_by(email=email).first()
                if u:
                    return u
        except Exception as e:
            print(f"[AUTH DEBUG] JWT decode failed: {e}")
    raise HTTPException(401, "Authentification requise (JWT ou X-API-Key)")


@router.post("/predict", response_model=schemas.PredictionOut)
async def predict(
    file: UploadFile = File(...),
    source: str = "upload",
    user: models.User = Depends(_get_user_flexible),
    db: Session = Depends(get_db),
):
    if file.content_type not in ("image/jpeg", "image/png", "image/jpg"):
        raise HTTPException(400, "Format non supporté")
    content = await file.read()
    try:
        result = ml.predict(content)
    except ValueError as e:
        raise HTTPException(422, str(e))
    rec = models.Prediction(
        user_id=user.id,
        gesture=result["gesture"],
        confidence=result["confidence"],
        source=source,
        latency_ms=result["latency_ms"],
    )
    db.add(rec)
    db.commit()
    return result


@router.post("/predict_video")
async def predict_video(
    file: UploadFile = File(...),
    user: models.User = Depends(_get_user_flexible),
    db: Session = Depends(get_db),
):
    """Analyse une vidéo frame par frame et retourne le geste dominant."""
    if file.content_type not in (
        "video/mp4",
        "video/avi",
        "video/mov",
        "video/webm",
        "video/quicktime",
        "video/x-msvideo",
    ):
        raise HTTPException(400, "Format vidéo non supporté (mp4, avi, mov, webm)")

    content = await file.read()
    suffix = "." + file.filename.split(".")[-1] if "." in file.filename else ".mp4"

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        import cv2

        cap = cv2.VideoCapture(tmp_path)
        if not cap.isOpened():
            raise HTTPException(422, "Impossible d'ouvrir la vidéo")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        duration = total_frames / fps if fps > 0 else 0.0

        # Analyse 1 frame sur N (max 30 frames analysées)
        step = max(1, total_frames // 30) if total_frames > 0 else 1

        results = []
        frame_idx = 0
        analysed = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if frame_idx % step == 0:
                try:
                    _, buf = cv2.imencode(".jpg", frame)
                    res = ml.predict(buf.tobytes())
                    results.append(
                        {
                            "frame": frame_idx,
                            "time_s": round(frame_idx / fps, 2) if fps > 0 else 0.0,
                            "gesture": res["gesture"],
                            "confidence": res["confidence"],
                        }
                    )
                    analysed += 1
                except ValueError:
                    # Aucune main détectée sur cette frame → on ignore
                    pass
            frame_idx += 1

        cap.release()

        if not results:
            raise HTTPException(422, "Aucune main détectée dans la vidéo")

        # Geste dominant (le plus fréquent)
        gestures = [r["gesture"] for r in results]
        counter = Counter(gestures)
        dominant_gesture = counter.most_common(1)[0][0]

        # Confiance moyenne des frames du geste dominant
        dominant_frames = [r for r in results if r["gesture"] == dominant_gesture]
        avg_confidence = sum(r["confidence"] for r in dominant_frames) / len(
            dominant_frames
        )

        # Meilleure frame (plus haute confiance)
        best_frame = max(results, key=lambda r: r["confidence"])

        # Log en DB
        rec = models.Prediction(
            user_id=user.id,
            gesture=dominant_gesture,
            confidence=float(avg_confidence),
            source="video",
            latency_ms=float(duration * 1000),
        )
        db.add(rec)
        db.commit()

        return {
            "gesture": dominant_gesture,
            "confidence": float(avg_confidence),
            "best_frame_gesture": best_frame["gesture"],
            "best_frame_confidence": best_frame["confidence"],
            "frames_analysed": analysed,
            "frames_total": total_frames,
            "duration_s": round(duration, 2),
            "fps": round(fps, 1),
            "timeline": results[:30],
        }

    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass


@router.get("/history", response_model=list[schemas.PredictionRecord])
def history(
    limit: int = 50,
    user: models.User = Depends(_get_user_flexible),
    db: Session = Depends(get_db),
):
    return (
        db.query(models.Prediction)
        .filter_by(user_id=user.id)
        .order_by(models.Prediction.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/stats", response_model=schemas.StatsOut)
def stats(
    user: models.User = Depends(_get_user_flexible),
    db: Session = Depends(get_db),
):
    q = (
        db.query(models.Prediction.gesture, func.count())
        .group_by(models.Prediction.gesture)
        .all()
    )
    total = db.query(func.count(models.Prediction.id)).scalar()
    return {"total": total, "top_gestures": dict(q)}