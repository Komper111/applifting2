import { useEffect, useState } from "react";
import { getCities, type City } from "./api";
import WeatherCard from "./components/WeatherCard";

type State =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "ready"; cities: City[] };

function App() {
  const [state, setState] = useState<State>({ status: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    getCities(controller.signal)
      .then((cities) => setState({ status: "ready", cities }))
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        const message = error instanceof Error ? error.message : "Unknown error";
        setState({ status: "error", message });
      });
    return () => controller.abort();
  }, []);

  return (
    <main className="min-h-screen bg-gray-100 w-full py-8 px-4">
      <h1 className="sr-only">Weather dashboard</h1>
      {state.status === "loading" && (
        <p role="status" className="text-center text-gray-600">
          Loading weather…
        </p>
      )}
      {state.status === "error" && (
        <p role="alert" className="text-center text-red-700">
          Could not load the dashboard: {state.message}
        </p>
      )}
      {state.status === "ready" && (
        <ul className="mx-auto max-w-7xl grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-x-2 gap-y-4">
          {state.cities.map((city) => (
            <li key={city.id}>
              <WeatherCard city={city} />
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}

export default App;
