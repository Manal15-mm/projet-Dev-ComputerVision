import cv2
import numpy as np
import joblib
import time
import mediapipe as mp
from pathlib import Path

ART = Path(__file__).parent.parent / "artifacts"

class MLService:
    _inst = None

    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
            cls._inst.model = joblib.load(ART / "model.pkl")
            cls._inst.le = joblib.load(ART / "label_encoder.pkl")
            cls._inst.mp = mp.solutions.hands
        return cls._inst

    def _extract(self, img_bgr):
        """Extrait 21 landmarks × (x, y, z) = 63 features normalisées."""
        if len(img_bgr.shape) == 2:
            img_bgr = cv2.cvtColor(img_bgr, cv2.COLOR_GRAY2BGR)
        elif img_bgr.shape[2] == 4:
            img_bgr = cv2.cvtColor(img_bgr, cv2.COLOR_BGRA2BGR)

        img = cv2.resize(img_bgr, (480, 480))
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        with self.mp.Hands(
            static_image_mode=True,
            max_num_hands=1,
            min_detection_confidence=0.3,
        ) as hands:
            res = hands.process(rgb)
            if not res.multi_hand_landmarks:
                return None

            # 21 landmarks × 3 coords (x, y, z) = 63 features
            pts = np.array(
                [[p.x, p.y, p.z] for p in res.multi_hand_landmarks[0].landmark]
            )

            # Normalisation : centrage poignet + scale max norme
            pts = pts - pts[0]
            s = np.max(np.linalg.norm(pts, axis=1))
            if s > 0:
                pts = pts / s

            return pts.flatten()  # (63,)

    def _extract_with_variants(self, img_bgr):
        """Essaie plusieurs variantes pour maximiser la détection."""
        candidates = [
            img_bgr,
            cv2.flip(img_bgr, 1),
            cv2.convertScaleAbs(img_bgr, alpha=1.4, beta=25),
            cv2.convertScaleAbs(img_bgr, alpha=0.8, beta=-15),
        ]
        for c in candidates:
            feat = self._extract(c)
            if feat is not None:
                return feat
        return None

    def predict(self, image_bytes: bytes) -> dict:
        t0 = time.time()
        arr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Image invalide")

        feat = self._extract(img)
        if feat is None:
            feat = self._extract_with_variants(img)
        if feat is None:
            raise ValueError("Aucune main détectée — essayez une image plus claire")

        proba = self.model.predict_proba([feat])[0]
        idx = int(np.argmax(proba))
        return {
            "gesture": self.le.inverse_transform([idx])[0],
            "confidence": float(proba[idx]),
            "latency_ms": (time.time() - t0) * 1000,
        }