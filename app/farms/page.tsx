"use client";

import { useState } from "react";

export default function FarmsPage() {
  const [farmName, setFarmName] = useState("");
  const [location, setLocation] = useState("");
  const [area, setArea] = useState("");
  const [soilType, setSoilType] = useState("");

  const [cropName, setCropName] = useState("");
  const [growingSeason, setGrowingSeason] = useState("");
  const [intendedUse, setIntendedUse] = useState("");

  const [message, setMessage] = useState("");
  const [submittedFarm, setSubmittedFarm] = useState<{
    farmName: string;
    location: string;
    area: string;
    soilType: string;
    cropName: string;
    growingSeason: string;
    intendedUse: string;
  } | null>(null);

  const cropList = [
    "Rice",
    "Wheat",
    "Maize",
    "Jowar",
    "Bajra",
    "Ragi",
    "Barley",
    "Cotton",
    "Sugarcane",
    "Soybean",
    "Groundnut",
    "Mustard",
    "Chickpea (Gram)",
    "Green Gram (Moong)",
    "Black Gram (Urad)",
    "Lentils",
    "Peas",
    "Sunflower",
    "Sesame",
    "Safflower",
    "Castor",
    "Jute",
    "Tobacco",
    "Potato",
    "Tomato",
    "Onion",
    "Chilli",
    "Mango",
    "Banana",
    "Coconut",
    "Tea",
    "Coffee",
    "Rubber",
    "Berseem",
    "Napier Grass",
    "Watermelon",
    "Cucumber",
    "Other",
  ];

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setMessage("");

    const farmData = {
      farmName: farmName.trim(),
      location: location.trim(),
      area,
      soilType,
      cropName,
      growingSeason,
      intendedUse,
    };

    setSubmittedFarm(farmData);
    setMessage("Farm details validated successfully!");
    console.log("CropSentry farm details:", farmData);
  }

  const inputClass =
    "w-full rounded-lg border border-gray-300 bg-white px-4 py-3 text-gray-900 outline-none transition focus:border-green-600 focus:ring-2 focus:ring-green-100";

  const labelClass = "mb-2 block text-sm font-medium text-gray-700";

  return (
    <main className="min-h-screen bg-gray-50 px-4 py-10 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl">
        <div className="mb-8">
          <a
            href="/dashboard"
            className="text-sm font-medium text-green-700 hover:text-green-800"
          >
            ← Back to Dashboard
          </a>

          <h1 className="mt-4 text-3xl font-bold tracking-tight text-gray-900">
            Add Your Farm
          </h1>

          <p className="mt-2 text-gray-600">
            Enter your farm details and crop information for CropSentry.
          </p>
        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-8 rounded-2xl border border-gray-200 bg-white p-6 shadow-sm sm:p-8"
        >
          {/* Farm Information */}
          <section>
            <h2 className="mb-5 text-xl font-semibold text-gray-900">
              Farm Information
            </h2>

            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
              <div>
                <label htmlFor="farmName" className={labelClass}>
                  Farm Name
                </label>
                <input
                  id="farmName"
                  name="farmName"
                  type="text"
                  placeholder="Enter farm name"
                  value={farmName}
                  onChange={(e) => setFarmName(e.target.value)}
                  className={inputClass}
                  required
                />
              </div>

              <div>
                <label htmlFor="location" className={labelClass}>
                  Farm Location
                </label>
                <input
                  id="location"
                  name="location"
                  type="text"
                  placeholder="Village, district or state"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  className={inputClass}
                  required
                />
              </div>

              <div>
                <label htmlFor="area" className={labelClass}>
                  Farm Area (acres)
                </label>
                <input
                  id="area"
                  name="area"
                  type="number"
                  min="0.01"
                  step="any"
                  placeholder="Enter farm area"
                  value={area}
                  onChange={(e) => setArea(e.target.value)}
                  className={inputClass}
                  required
                />
              </div>

              <div>
                <label htmlFor="soilType" className={labelClass}>
                  Soil Type
                </label>
                <select
                  id="soilType"
                  name="soilType"
                  value={soilType}
                  onChange={(e) => setSoilType(e.target.value)}
                  className={inputClass}
                  required
                >
                  <option value="">Select soil type</option>
                  <option value="clay">Clay</option>
                  <option value="sandy">Sandy</option>
                  <option value="silty">Silty</option>
                  <option value="loamy">Loamy</option>
                  <option value="black">Black Soil</option>
                  <option value="red">Red Soil</option>
                  <option value="alluvial">Alluvial Soil</option>
                  <option value="other">Other / Unknown</option>
                </select>
              </div>
            </div>
          </section>

          <div className="border-t border-gray-200" />

          {/* Crop Information */}
          <section>
            <h2 className="mb-2 text-xl font-semibold text-gray-900">
              Crop Information
            </h2>

            <p className="mb-5 text-sm text-gray-600">
              Select the actual crop, its growing season and its intended use
              separately.
            </p>

            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
              <div>
                <label htmlFor="cropName" className={labelClass}>
                  Crop Name
                </label>
                <select
                  id="cropName"
                  name="cropName"
                  value={cropName}
                  onChange={(e) => setCropName(e.target.value)}
                  className={inputClass}
                  required
                >
                  <option value="">Select crop</option>
                  {cropList.map((crop) => (
                    <option key={crop} value={crop}>
                      {crop}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="growingSeason" className={labelClass}>
                  Growing Season
                </label>
                <select
                  id="growingSeason"
                  name="growingSeason"
                  value={growingSeason}
                  onChange={(e) => setGrowingSeason(e.target.value)}
                  className={inputClass}
                  required
                >
                  <option value="">Select growing season</option>
                  <option value="kharif">Kharif</option>
                  <option value="rabi">Rabi</option>
                  <option value="zaid">Zaid</option>
                  <option value="perennial">Perennial</option>
                  <option value="other">Other / Region-specific</option>
                </select>
              </div>

              <div className="sm:col-span-2">
                <label htmlFor="intendedUse" className={labelClass}>
                  Intended Use / Crop Category
                </label>
                <select
                  id="intendedUse"
                  name="intendedUse"
                  value={intendedUse}
                  onChange={(e) => setIntendedUse(e.target.value)}
                  className={inputClass}
                  required
                >
                  <option value="">Select intended use</option>
                  <option value="food crop">Food Crop</option>
                  <option value="cash crop">Cash Crop</option>
                  <option value="fodder crop">Fodder Crop</option>
                  <option value="oilseed">Oilseed Crop</option>
                  <option value="plantation">Plantation Crop</option>
                  <option value="horticulture">Horticulture Crop</option>
                  <option value="other">Other</option>
                </select>
              </div>
            </div>
          </section>

          {/* Submit */}
          <div className="border-t border-gray-200 pt-6">
            <button
              type="submit"
              className="w-full rounded-lg bg-green-700 px-6 py-3 font-semibold text-white transition hover:bg-green-800 focus:outline-none focus:ring-2 focus:ring-green-600 focus:ring-offset-2 sm:w-auto"
            >
              Save Farm Details
            </button>

            {message && (
              <p
                role="status"
                className="mt-4 rounded-lg bg-green-50 p-3 text-sm font-medium text-green-800"
              >
                {message}
              </p>
            )}
          </div>
        </form>

        {/* Submission Preview */}
        {submittedFarm && (
          <section className="mt-8 rounded-2xl border border-green-200 bg-white p-6 shadow-sm">
            <h2 className="mb-4 text-xl font-semibold text-gray-900">
              Submitted Farm Details
            </h2>

            <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <dt className="text-sm text-gray-500">Farm Name</dt>
                <dd className="font-medium text-gray-900">
                  {submittedFarm.farmName}
                </dd>
              </div>

              <div>
                <dt className="text-sm text-gray-500">Location</dt>
                <dd className="font-medium text-gray-900">
                  {submittedFarm.location}
                </dd>
              </div>

              <div>
                <dt className="text-sm text-gray-500">Area</dt>
                <dd className="font-medium text-gray-900">
                  {submittedFarm.area} acres
                </dd>
              </div>

              <div>
                <dt className="text-sm text-gray-500">Soil Type</dt>
                <dd className="font-medium capitalize text-gray-900">
                  {submittedFarm.soilType}
                </dd>
              </div>

              <div>
                <dt className="text-sm text-gray-500">Crop Name</dt>
                <dd className="font-medium text-gray-900">
                  {submittedFarm.cropName}
                </dd>
              </div>

              <div>
                <dt className="text-sm text-gray-500">Growing Season</dt>
                <dd className="font-medium capitalize text-gray-900">
                  {submittedFarm.growingSeason}
                </dd>
              </div>

              <div>
                <dt className="text-sm text-gray-500">Intended Use</dt>
                <dd className="font-medium capitalize text-gray-900">
                  {submittedFarm.intendedUse}
                </dd>
              </div>
            </dl>

            <p className="mt-5 text-sm text-gray-500">
              Preview only: these details are held in the current page state
              and are not saved to a database yet.
            </p>
          </section>
        )}
      </div>
    </main>
  );
}
