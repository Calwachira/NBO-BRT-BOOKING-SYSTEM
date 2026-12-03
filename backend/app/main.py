from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect
from app import config, models
from app.database import Base, engine
from app.api import catalog, bookings, sms

@asynccontextmanager
async def lifespan(app):
    insp = inspect(engine)   # older demo databases lack the SACCO column: reset them
    if insp.has_table("bookings") and "sacco" not in [c["name"] for c in insp.get_columns("bookings")]:
        print("Upgrading database: old demo bookings were cleared.")
        Base.metadata.drop_all(engine, tables=[models.BookedSeat.__table__, models.Booking.__table__])
    Base.metadata.create_all(engine)   # creates tables on first start
    yield

app = FastAPI(title="Nairobi BRT Booking API", lifespan=lifespan)
app.include_router(catalog.router)
app.include_router(bookings.router)
app.include_router(bookings.verify_router)
app.include_router(sms.router)
app.mount("/", StaticFiles(directory=config.FRONTEND_DIR, html=True), name="static")
