from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .. import models, schemas, security
from ..database import get_db

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=schemas.UserOut)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    # Vérifier si l'email existe déjà
    existing = db.query(models.User).filter_by(email=payload.email).first()
    if existing:
        raise HTTPException(400, "Email déjà utilisé")
    try:
        user = models.User(
            email=payload.email,
            hashed_password=security.hash_password(payload.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(400, f"Erreur base de données : {str(e.orig)}")
    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"Erreur serveur : {str(e)}")

@router.post("/login", response_model=schemas.Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(models.User).filter_by(email=form.username).first()
    if not user or not security.verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Identifiants invalides")
    return {"access_token": security.create_access_token(user.email)}

@router.post("/api-key", response_model=schemas.UserOut)
def create_api_key(
    current: models.User = Depends(security.get_current_user),
    db: Session = Depends(get_db),
):
    current.api_key = security.generate_api_key()
    db.commit()
    db.refresh(current)
    return current