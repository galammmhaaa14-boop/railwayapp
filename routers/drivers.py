from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, auth
from pydantic import BaseModel

router = APIRouter(
    prefix="/drivers",
    tags=["drivers"],
)

class LocationUpdate(BaseModel):
    lat: float
    lng: float

class DriverStatusUpdate(BaseModel):
    is_online: bool

@router.post("/location")
def update_location(location: LocationUpdate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(models.get_db)):
    if current_user.role != "driver" or not current_user.driver_profile:
        raise HTTPException(status_code=400, detail="Not a driver")
    
    driver = current_user.driver_profile
    driver.current_lat = location.lat
    driver.current_lng = location.lng
    db.commit()
    return {"status": "updated"}

@router.post("/status")
def update_status(status: DriverStatusUpdate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(models.get_db)):
    if current_user.role != "driver" or not current_user.driver_profile:
        raise HTTPException(status_code=400, detail="Not a driver")
    
    if not current_user.driver_profile.is_approved:
        raise HTTPException(status_code=400, detail="Driver not approved yet")

    driver = current_user.driver_profile
    driver.is_online = status.is_online
    db.commit()
    return {"status": "online" if status.is_online else "offline"}
