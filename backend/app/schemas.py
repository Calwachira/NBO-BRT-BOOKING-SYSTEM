import datetime as dt
from pydantic import BaseModel, Field

class BookingIn(BaseModel):
    route: str
    sacco: str = Field(min_length=2, max_length=40)
    direction: str
    date: dt.date
    dep: int
    board: str
    alight: str
    pax: int = Field(ge=1, le=6)
    name: str = Field(min_length=2, max_length=60)
    phone: str = Field(pattern=r"^(\+254|0)[17]\d{8}$")

class CancelIn(BaseModel):
    phone: str
