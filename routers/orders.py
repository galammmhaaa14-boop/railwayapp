from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, auth
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(
    prefix="/orders",
    tags=["orders"],
)

class OrderCreate(BaseModel):
    pickup_lat: float
    pickup_lng: float
    pickup_address: str = None
    dropoff_lat: float
    dropoff_lng: float
    dropoff_address: str = None

class OrderResponse(BaseModel):
    id: int
    user_id: int
    driver_id: int = None
    status: str
    pickup_lat: float
    pickup_lng: float
    dropoff_lat: float
    dropoff_lng: float
    created_at: datetime
    
    class Config:
        orm_mode = True

@router.post("/", response_model=OrderResponse)
def create_order(order: OrderCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(models.get_db)):
    new_order = models.Order(
        user_id=current_user.id,
        pickup_lat=order.pickup_lat,
        pickup_lng=order.pickup_lng,
        pickup_address=order.pickup_address,
        dropoff_lat=order.dropoff_lat,
        dropoff_lng=order.dropoff_lng,
        dropoff_address=order.dropoff_address,
        status=models.OrderStatus.PENDING
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return new_order

@router.get("/my-orders", response_model=List[OrderResponse])
def get_my_orders(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(models.get_db)):
    return db.query(models.Order).filter(models.Order.user_id == current_user.id).order_by(models.Order.created_at.desc()).all()

@router.get("/available", response_model=List[OrderResponse])
def get_available_orders(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(models.get_db)):
    if current_user.role != models.UserRole.DRIVER:
        raise HTTPException(status_code=400, detail="Only drivers can view available orders")
    
    # Check if driver is approved and online
    if not current_user.driver_profile or not current_user.driver_profile.is_approved:
         raise HTTPException(status_code=400, detail="Driver not approved")
         
    return db.query(models.Order).filter(models.Order.status == models.OrderStatus.PENDING).all()

@router.put("/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, status: str, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(models.get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Logic for status updates
    if current_user.role == models.UserRole.DRIVER:
        # Driver accepting order
        if status == models.OrderStatus.ACCEPTED:
             if order.status != models.OrderStatus.PENDING:
                 raise HTTPException(status_code=400, detail="Order already taken")
             order.driver_id = current_user.driver_profile.id
             order.status = models.OrderStatus.ACCEPTED
        
        # Driver picking up / completing
        elif status in [models.OrderStatus.PICKED_UP, models.OrderStatus.COMPLETED]:
             if order.driver_id != current_user.driver_profile.id:
                 raise HTTPException(status_code=400, detail="Not your order")
             order.status = status
             
    elif current_user.role == models.UserRole.ADMIN:
        order.status = status # Admin can force status
        
    db.commit()
    db.refresh(order)
    return order
