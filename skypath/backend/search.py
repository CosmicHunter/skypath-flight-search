from datetime import datetime
from zoneinfo import ZoneInfo

MIN_DOMESTIC = 45
MIN_INTERNATIONAL = 90
MAX_LAYOVER = 360

class FlightSearchEngine:
    def __init__(self, data):
        self.airports = {a["code"]: a for a in data["airports"]}
        self.flights = data["flights"]
        self.graph = {}
        self._build_graph()

    def _build_graph(self):
        for flight in self.flights:
            self.graph.setdefault(flight["origin"], []).append(flight)

    def _to_utc(self, flight, field):
        if field == "departureTime":
            airport = self.airports[flight["origin"]]
        else:
            airport = self.airports[flight["destination"]]

        local_time = datetime.fromisoformat(flight[field])
        return local_time.replace(tzinfo=ZoneInfo(airport["timezone"])).astimezone(ZoneInfo("UTC"))

    def _is_valid_layover(self, prev, curr):
        arrival = self._to_utc(prev, "arrivalTime")
        departure = self._to_utc(curr, "departureTime")

        layover_minutes = (departure - arrival).total_seconds() / 60
        if layover_minutes < 0:
            return False

        prev_country = self.airports[prev["destination"]]["country"]
        curr_country = self.airports[curr["origin"]]["country"]

        min_required = MIN_DOMESTIC if prev_country == curr_country else MIN_INTERNATIONAL

        return min_required <= layover_minutes <= MAX_LAYOVER

    def search(self, origin, destination, date):
        if origin not in self.airports or destination not in self.airports:
            return []

        results = []

        def dfs(path):
            last = path[-1]

            if len(path) > 3:
                return

            if last["destination"] == destination:
                results.append(self._build_itinerary(path))
                return

            for next_flight in self.graph.get(last["destination"], []):
                if next_flight in path:
                    continue
                if not self._is_valid_layover(last, next_flight):
                    continue
                dfs(path + [next_flight])

        for flight in self.graph.get(origin, []):
            dep_date = datetime.fromisoformat(flight["departureTime"]).date()
            if dep_date == date:
                dfs([flight])

        return sorted(results, key=lambda x: x["totalDuration"])

    def _build_itinerary(self, flights):
        segments = []
        total_price = 0

        start = self._to_utc(flights[0], "departureTime")
        end = self._to_utc(flights[-1], "arrivalTime")

        layovers = []

        for i, f in enumerate(flights):
            segments.append({
                "flightNumber": f["flightNumber"],
                "airline": f["airline"],
                "origin": f["origin"],
                "destination": f["destination"],
                "departureTime": f["departureTime"],
                "arrivalTime": f["arrivalTime"],
                "price": f["price"]
            })
            total_price += f["price"]

            if i > 0:
                prev = flights[i - 1]
                arrival = self._to_utc(prev, "arrivalTime")
                departure = self._to_utc(f, "departureTime")
                layover_minutes = int((departure - arrival).total_seconds() / 60)
                layovers.append({
                    "airport": f["origin"],
                    "durationMinutes": layover_minutes
                })

        total_duration = int((end - start).total_seconds() / 60)

        return {
            "segments": segments,
            "layovers": layovers,
            "totalDuration": total_duration,
            "totalPrice": round(total_price, 2)
        }
