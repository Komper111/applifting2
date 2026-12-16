import {
  DropletsIcon,
  EyeIcon,
  GaugeIcon,
  SunriseIcon,
  SunsetIcon,
  ThermometerIcon,
  WindIcon,
  type LucideIcon,
} from "lucide-react";
import type { City } from "../api";

const UNIT_LABELS = {
  metric: { temp: "°C", speed: "m/s" },
  imperial: { temp: "°F", speed: "mph" },
} as const;

const formatTime = (timestamp: number) =>
  new Date(timestamp * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

const StatTile = ({ icon: Icon, label, value, hint }: { icon: LucideIcon; label: string; value: string; hint?: string }) => (
  <div className="bg-gray-50 p-3 rounded-lg border border-gray-200">
    <div className="flex items-center gap-2 text-sm font-medium text-gray-700 mb-1">
      <Icon className="min-w-4 w-4" aria-hidden="true" />
      {label}
    </div>
    <div className="text-lg font-semibold text-gray-900">{value}</div>
    {hint && <div className="text-xs text-gray-500">{hint}</div>}
  </div>
);

const WeatherCard = ({ city }: { city: City }) => {
  const { weather } = city;

  if (!weather) {
    return (
      <article className="max-w-md mx-auto bg-white rounded-xl shadow-lg w-full p-6">
        <h2 className="text-xl font-bold text-gray-900">{city.name}</h2>
        <p className="text-gray-600">Weather is not available right now.</p>
      </article>
    );
  }

  const units = UNIT_LABELS[weather.units];

  return (
    <article className="max-w-md mx-auto bg-white rounded-xl shadow-lg overflow-hidden w-full">
      <header className="bg-gradient-to-r from-blue-500 to-blue-600 px-6 py-4 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">{weather.name}</h2>
          <p className="text-blue-100 capitalize">{weather.description}</p>
        </div>
        <img
          src={`https://openweathermap.org/img/wn/${weather.icon}@4x.png`}
          alt={weather.description}
          className="w-16 h-16"
        />
      </header>

      <div className="p-6 space-y-4">
        <section className="bg-gradient-to-r from-orange-50 to-red-50 p-4 rounded-lg border border-orange-100">
          <h3 className="flex items-center gap-2 text-lg font-semibold text-orange-800 mb-3">
            <ThermometerIcon className="w-5 h-5" aria-hidden="true" />
            Temperature
          </h3>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <div className="text-2xl font-bold text-orange-900">
                {weather.temp}
                {units.temp}
              </div>
              <div className="text-sm text-orange-700">Current</div>
            </div>
            <div>
              <div className="text-lg font-semibold text-orange-800">
                Feels like {weather.feelsLike}
                {units.temp}
              </div>
              <div className="text-sm text-orange-600">
                {weather.tempMin}
                {units.temp} – {weather.tempMax}
                {units.temp}
              </div>
            </div>
          </div>
        </section>

        <div className="grid grid-cols-2 gap-4">
          <StatTile icon={GaugeIcon} label="Pressure" value={`${weather.pressure} hPa`} />
          <StatTile icon={DropletsIcon} label="Humidity" value={`${weather.humidity}%`} />
          <StatTile
            icon={WindIcon}
            label="Wind"
            value={`${weather.windSpeed} ${units.speed}`}
            hint={weather.windDeg === null ? undefined : `${weather.windDeg}°`}
          />
          <StatTile
            icon={EyeIcon}
            label="Visibility"
            value={weather.visibility === null ? "–" : `${(weather.visibility / 1_000).toFixed(1)} km`}
          />
        </div>

        <div className="bg-gradient-to-r from-yellow-50 to-orange-50 p-4 rounded-lg border border-yellow-100 grid grid-cols-2 gap-4">
          <div className="flex items-center gap-2">
            <SunriseIcon className="min-w-4 w-4" aria-hidden="true" />
            <div>
              <div className="text-sm font-medium text-yellow-800">Sunrise</div>
              <div className="text-lg font-semibold text-yellow-900">{formatTime(weather.sunrise)}</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <SunsetIcon className="min-w-4 w-4" aria-hidden="true" />
            <div>
              <div className="text-sm font-medium text-orange-800">Sunset</div>
              <div className="text-lg font-semibold text-orange-900">{formatTime(weather.sunset)}</div>
            </div>
          </div>
        </div>
      </div>
    </article>
  );
};

export default WeatherCard;
