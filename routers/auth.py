from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, auth
from pydantic import BaseModel

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

class UserCreate(BaseModel):
    phone: str
    password: str
    email: str = None
    role: str = "user" # user or driver. Admin is pre-seeded.

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    role: str
    name: str = ""

@router.post("/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(models.get_db)):
    db_user = db.query(models.User).filter(models.User.phone == user.phone).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(phone=user.phone, email=user.email, hashed_password=hashed_password, role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # If driver, create driver profile
    if user.role == "driver":
        new_driver = models.Driver(user_id=new_user.id, is_approved=False)
        db.add(new_driver)
        db.commit()

    access_token = auth.create_access_token(data={"sub": new_user.phone, "role": new_user.role})
    return {"access_token": access_token, "token_type": "bearer", "user_id": new_user.id, "role": new_user.role, "name": new_user.phone}

@router.post("/login", response_model=Token)
def login(form_data: UserCreate, db: Session = Depends(models.get_db)): # Reusing UserCreate for simple JSON login
    user = db.query(models.User).filter(models.User.phone == form_data.phone).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.phone, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer", "user_id": user.id, "role": user.role, "name": user.phone}
