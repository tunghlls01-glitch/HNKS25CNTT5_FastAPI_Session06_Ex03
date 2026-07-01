from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
app = FastAPI()
rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]
room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class Room(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: str

@app.post("/rooms")
def create_room(room: Room):
    for i in rooms:
        if i["code"].upper() == room.code.upper():
            raise HTTPException(
                status_code=400,
                detail="Không trùng code"
            )
    if room.status.upper() not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException (
            status_code=400,
            detail="Trạng thái không hợp lệ"
        )
    new_room = {
        "id": len(rooms) + 1,
        **room.model_dump()
    }
    rooms.append(new_room)
    return  {
        "mesage": "Đặt phòng thành công",
        "data": new_room
    }

@app.get("/rooms/{room_id}")
def get_room_id(room_id: int):
    lst = []
    for i in rooms:
        if i["id"] == room_id:
            lst.append(i)
            return {
                "message": "Lấy chi tiết phòng học theo id",
                "data": i
            }
    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )

@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: Room):
    for i in rooms:
        if i["id"] != room_id and i["code"].upper() == room.code.upper():
            raise HTTPException(
                status_code=400,
                detail="Code đã tồn tại"
            )
    if room.status.upper() not in ["AVAILABLE","IN_USE","MAINTENANCE"]:
        raise HTTPException(
            status_code=400,
            detail="Trạng thái không hợp lệ"
        )
    for i in rooms:
        if i["id"] == room_id:
            i.update(room.model_dump())
            return {
                "message": "cập nhật phòng học thành công"
            }
    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )
@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for i in rooms:
        if i["id"] == room_id:
            rooms.remove(i)
            return {
                "message": "xóa phòng học thành công"
            }
    raise HTTPException(
        status_code=404,
        detail="Room not found"
    )

class RoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str
    slot: str
@app.post("/room-bookings")
def create_bookings(room_booking : RoomBooking):
    room = None
    for i in rooms:
        if i["id"] == room_booking.room_id:
            room = i
            break
    if room is None:
        raise HTTPException(
            status_code=404,
            detail="không có phòng"
        )
    if room["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Phòng không có sẵn"
        )
    if room_booking.student_count > room["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Phòng không có sẵn"       
        )
    if room_booking.slot not in ["MORNING","AFTERNOON","EVENING"]:
        raise ValueError("Không đúng định dạng slot")
    for b in room_bookings:
        if (
            b["room_id"] == room_booking.room_id and b["date"] == room_booking.date and b["slot"] == room_booking.slot):
                raise HTTPException(
                    status_code=400,
                    detail="Phòng không có sẵn"
                )
    new_booking = {
        "id": len(room_bookings)+1,
        **room_booking.model_dump()
    }
    room_bookings.append(new_booking)
    return{
        "message": "Đặt lịch thành công"
    }

@app.get("/room-bookings")
def get_booking():
    return {
        "message": "Lịch đã đặt",
        "data": room_bookings
    }

@app.get("/rooms")
def search_rooms(keyword: Optional[str] = None, status: Optional[str] = None, min_capacity: Optional[int] = None):
    lst = rooms
    if keyword:
        lst = list(filter(lambda value: keyword.lower() in value["name"].lower() or keyword.lower() in value["code"].lower(),lst))
    if status:lst = list(filter(lambda value: value["status"] == status,lst))

    if min_capacity is not None:lst = list(filter(lambda value: value["capacity"] >= min_capacity,lst))
    return {
        "message": "Lấy danh sách phòng học thành công",
        "data": lst
    }
