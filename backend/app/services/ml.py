"""Crowd-load forecaster (GradientBoosting on synthetic Nairobi commute data)."""
import datetime as dt
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from app.services.transit import ROUTES

RIDX = {k: i for i, k in enumerate(ROUTES)}

def _truth(h, dow, r, inb, rain, md, rng):
    peak = lambda c, w: np.exp(-((h - c) / w) ** 2)
    load = 0.22 + 0.12 * peak(13, 3)
    load += 0.62 * peak(7.3, 1.3) if inb else 0.18 * peak(7.3, 1.3)
    load += 0.62 * peak(17.8, 1.6) if not inb else 0.18 * peak(17.8, 1.6)
    load *= 0.62 if dow >= 5 else 1
    load *= [1.1, 1.0, 0.9, 0.92, 0.92, 0.95][r]
    load += 0.08 * rain + (0.05 if md >= 25 or md <= 2 else 0)
    return float(np.clip(load + rng.normal(0, 0.04), 0.03, 1))

def _train():
    rng = np.random.default_rng(7)
    X, y = [], []
    for _ in range(8000):
        row = [rng.uniform(5, 22), rng.integers(0, 7), rng.integers(0, len(ROUTES)),
               rng.integers(0, 2), int(rng.random() < .25), rng.integers(1, 29)]
        X.append(row); y.append(_truth(*row, rng))
    return GradientBoostingRegressor(n_estimators=160, max_depth=4, random_state=7).fit(X, y)

MODEL = _train()

def rain_for(d: dt.date):   # stand-in for a weather API
    return int((d.toordinal() * 2654435761) % 100 < 25)

def predict(route, direction, d, minutes):
    inb = 1 if direction == "to_cbd" else 0
    X = [[(m % 1440) / 60, d.weekday(), RIDX[route], inb, rain_for(d), d.day] for m in minutes]
    return np.clip(MODEL.predict(X), 0.03, 1.0)
