from pydantic import BaseModel, Field
from typing import Any, Optional
from datetime import datetime


class ParkingSlotSchema(BaseModel):
    id: int
    slot_code: str
    zone_name: str
    max_weight: int
    is_available: bool

    class Config:
        from_attributes = True


class ParkingSlotCreate(BaseModel):
    slot_code: str = Field(..., description="Mã vị trí đỗ, không được trùng")
    zone_name: str = Field(..., min_length=3,
                           description="Tên khu vực, không được để trống và tối thiểu 3 ký tự")
    max_weight: int = Field(..., gt=0,
                            description="Tải trọng tối đa (kg), phải lớn hơn 0")


class StandardResponse(BaseModel):
    statusCode: int
    message: str
    error: Optional[str] = None
    data: Any
    path: str
    timestamp: str = Field(
        default_factory=lambda: datetime.now().isoformat() + "Z")
