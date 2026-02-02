from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, orders, drivers, admin
from .models import Base, engine

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="DOT Delivery API", version="0.1.0")

# CORS configuration
origins = ["*"]  # For MVP, allow all origins. In production, restrict this.

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(orders.router)
app.include_router(drivers.router)
app.include_router(admin.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to DOT Delivery API"}
