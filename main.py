from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import Session
from geopy.distance import geodesic
from database import Base, engine, SessionLocal



app = FastAPI(title="Address Book API")


# -------------------------------
# Database Model
# -------------------------------
class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)




Base.metadata.create_all(bind=engine)



# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------
# Create Address
# ---------------------------
@app.post("/addresses/")
def create_address(name: str, latitude: float, longitude: float, db: Session = Depends(get_db)):
    addr = Address(name=name, latitude=latitude, longitude=longitude)
    db.add(addr)
    db.commit()
    db.refresh(addr)
    return addr


# ---------------------------
# Get All Addresses
# ---------------------------
@app.get("/addresses/")
def get_all(db: Session = Depends(get_db)):
    return db.query(Address).all()


# ---------------------------
# Update Address
# ---------------------------
@app.put("/addresses/{id}")
def update_address(id: int, name: str, latitude: float, longitude: float, db: Session = Depends(get_db)):
    addr = db.query(Address).filter(Address.id == id).first()
    if not addr:
        raise HTTPException(status_code=404, detail="Address not found")

    addr.name = name
    addr.latitude = latitude
    addr.longitude = longitude
    db.commit()
    db.refresh(addr)
    return addr


# ---------------------------
# Delete Address
# ---------------------------
@app.delete("/addresses/{id}")
def delete_address(id: int, db: Session = Depends(get_db)):
    addr = db.query(Address).filter(Address.id == id).first()
    if not addr:
        raise HTTPException(status_code=404, detail="Address not found")

    db.delete(addr)
    db.commit()
    return {"message": "Address deleted successfully"}


# ---------------------------
# Get Nearby Addresses
# ---------------------------
@app.get("/addresses/nearby/")
def nearby_addresses(lat: float, lon: float, distance: float, db: Session = Depends(get_db)):
    origin = (lat, lon)
    result = []

    for addr in db.query(Address).all():
        dist = geodesic(origin, (addr.latitude, addr.longitude)).km
        print(dist)
        if dist <= distance:
            result.append(addr)

    return result
