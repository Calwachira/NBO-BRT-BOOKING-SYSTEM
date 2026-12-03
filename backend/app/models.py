import datetime as dt
from sqlalchemy import String, Integer, Date, DateTime, ForeignKey, UniqueConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Booking(Base):
    __tablename__ = "bookings"
    ref: Mapped[str] = mapped_column(String(12), primary_key=True)
    route: Mapped[str] = mapped_column(String(20), index=True)
    sacco: Mapped[str] = mapped_column(String(40))
    direction: Mapped[str] = mapped_column(String(10))
    date: Mapped[dt.date] = mapped_column(Date, index=True)
    dep: Mapped[int] = mapped_column(Integer)
    board: Mapped[str] = mapped_column(String(40))
    alight: Mapped[str] = mapped_column(String(40))
    pax: Mapped[int] = mapped_column(Integer)
    seats_txt: Mapped[str] = mapped_column(String(40))
    fare: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(60))
    phone: Mapped[str] = mapped_column(String(16), index=True)
    pay_ref: Mapped[str] = mapped_column(String(16))
    status: Mapped[str] = mapped_column(String(12), default="confirmed")
    created: Mapped[dt.datetime] = mapped_column(DateTime, default=dt.datetime.utcnow)
    seats: Mapped[list["BookedSeat"]] = relationship(back_populates="booking", cascade="all, delete-orphan")

class BookedSeat(Base):
    """One row per held seat. The unique constraint makes double-booking impossible."""
    __tablename__ = "booked_seats"
    __table_args__ = (UniqueConstraint("route", "sacco", "direction", "date", "dep", "seat"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ref: Mapped[str] = mapped_column(ForeignKey("bookings.ref"))
    route: Mapped[str] = mapped_column(String(20))
    sacco: Mapped[str] = mapped_column(String(40))
    direction: Mapped[str] = mapped_column(String(10))
    date: Mapped[dt.date] = mapped_column(Date)
    dep: Mapped[int] = mapped_column(Integer)
    seat: Mapped[int] = mapped_column(Integer)
    booking: Mapped[Booking] = relationship(back_populates="seats")

class MessageLog(Base):
    """Audit trail of every SMS sent or received."""
    __tablename__ = "message_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    ref: Mapped[str | None] = mapped_column(String(12), index=True, nullable=True)
    direction: Mapped[str] = mapped_column(String(8), default="out")
    phone: Mapped[str] = mapped_column(String(16))
    body: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10))
    detail: Mapped[str] = mapped_column(Text, default="")
    created: Mapped[dt.datetime] = mapped_column(DateTime, default=dt.datetime.utcnow)
