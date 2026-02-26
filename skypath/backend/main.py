from fastapi import FastAPI, HTTPException, Query
from datetime import datetime
from search import FlightSearchEngine
import json

app = FastAPI()
engine = None

@app.on_event("startup")
def startup():
    global engine
    with open("/app/flights.json") as f:
        data = json.load(f)
    engine = FlightSearchEngine(data)

@app.get("/search")
def search(origin: str = Query(...), destination: str = Query(...), date: str = Query(...)):
    origin = origin.upper()
    destination = destination.upper()

    if origin == destination:
        raise HTTPException(status_code=400, detail="Origin and destination cannot be same")

    try:
        search_date = datetime.strptime(date, "%Y-%m-%d").date()
    except:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    results = engine.search(origin, destination, search_date)
    return {"itineraries": results}
