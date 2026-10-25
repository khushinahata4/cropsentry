
"use client";

import { useState } from "react";

export default function FarmsPage() {
  const [farmName, setFarmName] = useState("");
  const [location, setLocation] = useState("");
  const [cropType, setCropType] = useState("");
  const [area, setArea] = useState("");
  const [soilType, setSoilType] = useState("");
  const [message, setMessage] = useState("");

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setMessage(
      "Form validated successfully. Database integration will be added later."
    );
  }

  const inputClass =
    "mt-2 w-full rounded-xl border border-[#D8E2D4] bg-white px-4 py-3 outline-none focus:border-[#43834F] focus:ring-2 focus:ring-[#43834F]/15";

  return (
    <main className="min-h-screen bg-[#F6F8F3] px-5 py-8 text-[#183B2A] sm:px-8">
      <div className="mx-auto max-w-4xl">
        <a href="/dashboard" className="text-sm font-semibold text-[#347347] hover:underline">
          ← Back to dashboard
        </a>

        <header className="mt-7">
          <p className="text-sm font-semibold uppercase tracking-widest text-[#52865A]">
            Farm management
          </p>
          <h1 className="mt-3 text-3xl font-semibold sm:text-4xl">
            Add your farm
          </h1>
          <p className="mt-3 leading-7 text-[#6B7A6D]">
            Enter the basic information about your farm and the crop you are growing.
          </p>
        </header>

        <form
          onSubmit={handleSubmit}
          className="mt-8 space-y-6 rounded-3xl border border-[#E1E9DC] bg-white p-6 shadow-sm sm:p-9"
        >
          <div>
            <label htmlFor="farmName" className="text-sm font-medium">
              Farm name
            </label>
            <input
              id="farmName"
              value={farmName}
              onChange={(e) => setFarmName(e.target.value)}
              placeholder="e.g. Green Valley Farm"
              required
              className={inputClass}
            />
          </div>

          <div>
            <label htmlFor="location" className="text-sm font-medium">
              Farm location
            </label>
            <input
              id="location"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="Village, district or region"
              required
              className={inputClass}
            />
          </div>

          <div className="grid gap-6 sm:grid-cols-2">
            <div>
              <label htmlFor="cropType" className="text-sm font-medium">
                Crop type
              </label>
              <select
                id="cropType"
                value={cropType}
                onChange={(e) => setCropType(e.target.value)}
                required
                className={inputClass}
              >
                <option value="">Select a crop</option>
                <option value="rice">Rice</option>
                <option value="wheat">Wheat</option>
                <option value="maize">Maize</option>
                <option value="cotton">Cotton</option>
                <option value="sugarcane">Sugarcane</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div>
              <label htmlFor="area" className="text-sm font-medium">
                Farm area (acres)
              </label>
              <input
                id="area"
                type="number"
                min="0.01"
                step="any"
                value={area}
                onChange={(e) => setArea(e.target.value)}
                placeholder="e.g. 2.5"
                required
                className={inputClass}
              />
            </div>
          </div>

          <div>
            <label htmlFor="soilType" className="text-sm font-medium">
              Soil type
            </label>
            <select
              id="soilType"
              value={soilType}
              onChange={(e) => setSoilType(e.target.value)}
              required
              className={inputClass}
            >
              <option value="">Select soil type</option>
              <option value="sandy">Sandy</option>
              <option value="clay">Clay</option>
              <option value="loamy">Loamy</option>
              <option value="silty">Silty</option>
              <option value="other">Other / Unknown</option>
            </select>
          </div>

          <button
            type="submit"
            className="w-full rounded-xl bg-[#245C3A] px-5 py-3.5 font-semibold text-white transition hover:bg-[#19482D]"
          >
            Save farm details
          </button>

          {message && (
            <p
              role="status"
              className="rounded-xl bg-[#E8F1E3] p-4 text-sm text-[#245C3A]"
            >
              {message}
            </p>
          )}
        </form>
      </div>
    </main>
  );
}
