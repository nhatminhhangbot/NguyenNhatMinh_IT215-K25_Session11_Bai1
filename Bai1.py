from fastapi import FastAPI, Depends, status, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from datetime import datetime
from .database import *
from .models import *
from .schemas import *

Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    error_msg = f"Validation Error: {errors[0]['loc'][-1]} - {errors[0]['msg']}" if errors else "Invalid input"

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "statusCode": status.HTTP_400_BAD_REQUEST,
            "message": "Dữ liệu nhập liệu không hợp lệ",
            "error": error_msg,
            "data": None,
            "path": request.url.path,
            "timestamp": datetime.now().isoformat() + "Z"
        }
    )


@app.post("/parking-slots", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)
def create_parking_slot(request: Request, slot_in: ParkingSlotCreate, db: Session = Depends(get_db)):
    existing_slot = db.query(ParkingSlot).filter(
        ParkingSlot.slot_code == slot_in.slot_code).first()
    if existing_slot:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "statusCode": status.HTTP_400_BAD_REQUEST,
                "message": "Mã vị trí đỗ bị trùng lặp trên hệ thống",
                "error": "Bad Request - Duplicate slot_code",
                "data": None,
                "path": request.url.path,
                "timestamp": datetime.now().isoformat() + "Z"
            }
        )

    db_slot = ParkingSlot(
        slot_code=slot_in.slot_code,
        zone_name=slot_in.zone_name,
        max_weight=slot_in.max_weight
    )

    try:
        db.add(db_slot)
        db.commit()
        db.refresh(db_slot)

        return {
            "statusCode": status.HTTP_201_CREATED,
            "message": "Thêm vị trí đỗ xe thành công",
            "error": None,
            "data": {
                "id": db_slot.id,
                "slot_code": db_slot.slot_code,
                "zone_name": db_slot.zone_name,
                "max_weight": db_slot.max_weight,
                "is_available": db_slot.is_available
            },
            "path": request.url.path,
            "timestamp": datetime.now().isoformat() + "Z"
        }

    except Exception as e:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "statusCode": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "message": "Hệ thống cơ sở dữ liệu xảy ra sự cố nghẽn mạch",
                "error": str(e),
                "data": None,
                "path": request.url.path,
                "timestamp": datetime.now().isoformat() + "Z"
            }
        )


@app.get("/parking-slots", response_model=StandardResponse)
def get_all_parking_slots(request: Request, db: Session = Depends(get_db)):
    slots = db.query(ParkingSlot).all()

    return {
        "statusCode": status.HTTP_200_OK,
        "message": "Lấy danh sách vị trí đỗ xe thành công",
        "error": None,
        "data": [
            {
                "id": slot.id,
                "slot_code": slot.slot_code,
                "zone_name": slot.zone_name,
                "max_weight": slot.max_weight,
                "is_available": slot.is_available
            }
            for slot in slots
        ],
        "path": request.url.path,
        "timestamp": datetime.now().isoformat() + "Z"
    }


@app.get("/parking-slots/{slot_id}", response_model=StandardResponse)
def get_parking_slot_detail(slot_id: int, request: Request, db: Session = Depends(get_db)):
    slot = db.query(ParkingSlot).filter(ParkingSlot.id == slot_id).first()

    if not slot:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "statusCode": status.HTTP_404_NOT_FOUND,
                "message": "Parking slot not found",
                "error": "Not Found",
                "data": None,
                "path": request.url.path,
                "timestamp": datetime.now().isoformat() + "Z"
            }
        )

    return {
        "statusCode": status.HTTP_200_OK,
        "message": "Lấy thông tin chi tiết thành công",
        "error": None,
        "data": {
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available
        },
        "path": request.url.path,
        "timestamp": datetime.now().isoformat() + "Z"
    }
