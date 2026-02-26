import { useState } from "react";

export default function App() {
  const [origin, setOrigin] = useState("");
  const [destination, setDestination] = useState("");
  const [date, setDate] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const search = async () => {
    if (!origin || !destination || !date) {
      setError("All fields required");
      return;
    }

    setError("");
    setLoading(true);
    setResults([]);

    try {
      const res = await fetch(
        `http://localhost:8000/search?origin=${origin}&destination=${destination}&date=${date}`
      );

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Search failed");
      }

      const data = await res.json();
      setResults(data.itineraries);
    } catch (e) {
      setError(e.message);
    }

    setLoading(false);
  };

  return (
    <div style={{ padding: 40, fontFamily: "Arial" }}>
      <h2>SkyPath Flight Search</h2>

      <input placeholder="Origin (e.g. JFK)"
             onChange={e => setOrigin(e.target.value.toUpperCase())} />

      <input placeholder="Destination (e.g. LAX)"
             onChange={e => setDestination(e.target.value.toUpperCase())} />

      <input type="date" onChange={e => setDate(e.target.value)} />

      <button onClick={search}>Search</button>

      {loading && <p>Searching flights...</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}
      {!loading && results.length === 0 && !error && <p>No results found</p>}

      {results.map((it, i) => (
        <div key={i} style={{ border: "1px solid #ccc", marginTop: 20, padding: 15 }}>
          <h4>Total Duration: {it.totalDuration} minutes</h4>
          <h4>Total Price: ${it.totalPrice}</h4>

          {it.segments.map((seg, j) => (
            <div key={j}>
              {seg.flightNumber} | {seg.origin} → {seg.destination}
              <br />
              {seg.departureTime} → {seg.arrivalTime}
            </div>
          ))}

          {it.layovers.map((l, k) => (
            <div key={k}>
              Layover at {l.airport}: {l.durationMinutes} minutes
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
