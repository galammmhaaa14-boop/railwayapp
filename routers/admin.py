from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, auth
from typing import List
from pydantic import BaseModel

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
)

class DriverResponse(BaseModel):
    id: int
    user_id: int
    national_id: str = None
    is_approved: bool
    is_online: bool
    
    class Config:
        orm_mode = True

@router.get("/drivers", response_model=List[DriverResponse])
def get_all_drivers(current_user: models.User = Depends(auth.get_current_admin), db: Session = Depends(models.get_db)):
    return db.query(models.Driver).all()

@router.post("/drivers/{driver_id}/approve")
def approve_driver(driver_id: int, current_user: models.User = Depends(auth.get_current_admin), db: Session = Depends(models.get_db)):
    driver = db.query(models.Driver).filter(models.Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    driver.is_approved = True
    db.commit()
    return {"message": "Driver approved"}

@router.get("/orders", response_model=List[models.Order])
def get_all_orders(current_user: models.User = Depends(auth.get_current_admin), db: Session = Depends(models.get_db)):
    return db.query(models.Order).order_by(models.Order.created_at.desc()).all()
