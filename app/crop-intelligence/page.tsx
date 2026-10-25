
"use client";

import { useState } from "react";

export default function CropIntelligencePage() {
  const [crop, setCrop] = useState("");
  const [soilMoisture, setSoilMoisture] = useState("");
  const [temperature, setTemperature] = useState("");
  const [humidity, setHumidity] = useState("");
  const [rainfall, setRainfall] = useState("");
  const [message, setMessage] = useState("");

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage(
      "Your inputs are ready. The prediction API will be connected when the ML model is available."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-[#D8E2D4] bg-white px-4 py-3 outline-none focus:border-[#43834F] focus:ring-2 focus:ring-[#43834F]/15";

  return (
    <main className="min-h-screen bg-[#F6F8F3] px-5 py-8 text-[#183B2A] sm:px-8">
      <div className="mx-auto max-w-5xl">
        <a href="/dashboard" className="text-sm font-semibold text-[#347347] hover:underline">
          ← Back to dashboard
        </a>

        <header className="mt-7">
          <p className="text-sm font-semibold uppercase tracking-widest text-[#52865A]">
            Crop intelligence
          </p>
          <h1 className="mt-3 text-3xl font-semibold sm:text-4xl">
            Understand your crop conditions
          </h1>
          <p className="mt-3 max-w-2xl leading-7 text-[#6B7A6D]">
            Enter your available field measurements to prepare a crop
            water-stress assessment.
          </p>
        </header>

        <div className="mt-8 grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
          <form
            onSubmit={handleSubmit}
            className="space-y-6 rounded-3xl border border-[#E1E9DC] bg-white p-6 shadow-sm sm:p-8"
          >
            <h2 className="text-xl font-semibold">Field measurements</h2>

            <div>
              <label htmlFor="crop" className="text-sm font-medium">
                Crop type
              </label>
              <select
                id="crop"
                value={crop}
                onChange={(e) => setCrop(e.target.value)}
                required
                className={inputClass}
              >
                <option value="">Select crop</option>
                <option value="rice">Rice</option>
                <option value="wheat">Wheat</option>
                <option value="maize">Maize</option>
                <option value="cotton">Cotton</option>
                <option value="sugarcane">Sugarcane</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div>
              <label htmlFor="moisture" className="text-sm font-medium">
                Soil moisture (%)
              </label>
              <input
                id="moisture"
                type="number"
                min="0"
                max="100"
                step="any"
                value={soilMoisture}
                onChange={(e) => setSoilMoisture(e.target.value)}
                placeholder="e.g. 35"
                required
                className={inputClass}
              />
            </div>

            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label htmlFor="temperature" className="text-sm font-medium">
                  Temperature (°C)
                </label>
                <input
                  id="temperature"
                  type="number"
                  step="any"
                  value={temperature}
                  onChange={(e) => setTemperature(e.target.value)}
                  placeholder="e.g. 29"
                  required
                  className={inputClass}
                />
              </div>

              <div>
                <label htmlFor="humidity" className="text-sm font-medium">
                  Humidity (%)
                </label>
                <input
                  id="humidity"
                  type="number"
                  min="0"
                  max="100"
                  step="any"
                  value={humidity}
                  onChange={(e) => setHumidity(e.target.value)}
                  placeholder="e.g. 65"
                  required
                  className={inputClass}
                />
              </div>
            </div>

            <div>
              <label htmlFor="rainfall" className="text-sm font-medium">
                Recent rainfall (mm)
              </label>
              <input
                id="rainfall"
                type="number"
                min="0"
                step="any"
                value={rainfall}
                onChange={(e) => setRainfall(e.target.value)}
                placeholder="e.g. 12"
                required
                className={inputClass}
              />
            </div>

            <button
              type="submit"
              className="w-full rounded-xl bg-[#245C3A] px-5 py-3.5 font-semibold text-white transition hover:bg-[#19482D]"
            >
              Prepare assessment
            </button>

            {message && (
              <p role="status" className="rounded-xl bg-[#E8F1E3] p-4 text-sm leading-6 text-[#245C3A]">
                {message}
              </p>
            )}
          </form>

          <aside className="rounded-3xl border border-[#E1E9DC] bg-white p-6 sm:p-8">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#E8F1E3] text-2xl">
              🌿
            </div>
            <h2 className="mt-5 text-xl font-semibold">Assessment results</h2>
            <p className="mt-3 text-sm leading-7 text-[#6B7A6D]">
              Your crop assessment will appear here after the trained machine
              learning model is connected.
            </p>

            <div className="mt-6 rounded-2xl border border-dashed border-[#D7E2D2] bg-[#FAFCF8] p-5">
              <p className="text-sm font-semibold">No prediction available</p>
              <p className="mt-2 text-sm leading-6 text-[#718072]">
                Enter measurements and connect the ML service to generate a
                real assessment.
              </p>
            </div>

            <p className="mt-5 text-xs leading-5 text-[#819082]">
              Measurements alone do not establish crop water stress. Results
              depend on the validated model and its required input features.
            </p>
          </aside>
        </div>
      </div>
    </main>
  );
}
