// Typed client for the backend. The browser only talks to our API (via the /api proxy), never to
// OpenWeather directly, so no third-party key reaches the client.

const API_BASE = import.meta.env.VITE_API_URL ?? "/api";

export type Units = "metric" | "imperial";

export type Weather = {
  id: number;
  name: string;
  country: string;
  description: string;
  icon: string;
  temp: number;
  feelsLike: number;
  tempMin: number;
  tempMax: number;
  pressure: number;
  humidity: number;
  windSpeed: number;
  windDeg: number | null;
  visibility: number | null;
  sunrise: number;
  sunset: number;
  units: Units;
};

export type City = {
  id: number;
  name: string;
  searches: number;
  weather: Weather | null;
};

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = typeof body?.detail === "string" ? body.detail : response.statusText;
    throw new ApiError(response.status, detail);
  }
  return response.json() as Promise<T>;
}

export const getCities = (signal?: AbortSignal) => request<City[]>("/cities", { signal });

// Questions the model suggests for the saved cities' current weather; generated anew on each call.
export const getSuggestions = (signal?: AbortSignal) =>
  request<{ questions: string[] }>("/chat/suggestions", { signal });

export const sendChat = (messages: ChatMessage[]) =>
  request<{ reply: string }>("/chat", {
    method: "POST",
    body: JSON.stringify({ messages }),
  });
