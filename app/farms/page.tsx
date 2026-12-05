"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState, type FormEvent } from "react";
import { jsonRequest, workspaceRequest, WorkspaceError, type FarmDetails } from "../../lib/workspace";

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

const optionalFields = [
  { name: "soilType", label: "Soil type", options: ["Clay", "Sandy", "Silty", "Loamy", "Black", "Red", "Alluvial", "Other"] },
  { name: "growingSeason", label: "Growing season", options: ["Kharif", "Rabi", "Zaid", "Perennial", "Other"] },
  { name: "intendedUse", label: "Intended use", options: ["Food crop", "Cash crop", "Fodder crop", "Oilseed", "Plantation", "Horticulture", "Other"] },
];
const input = "mt-2 w-full rounded-lg border border-[#bdcbb9] bg-white px-3 py-2.5 text-[#183B2A] focus-visible:outline-2 focus-visible:outline-[#245C3A]";

export default function FarmsPage() {
  return <Suspense fallback={<p role="status" className="p-6">Loading form…</p>}><FarmRoute /></Suspense>;
}

function FarmRoute() {
  const id = useSearchParams().get("edit");
  return id === null ? <FarmEditor farm={null} /> : <EditFarm key={id} id={id} />;
}

function EditFarm({ id }: { id: string }) {
  const [target, setTarget] = useState<FarmDetails>();
  const [loadError, setLoadError] = useState("");
  const [loginPath, setLoginPath] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    workspaceRequest<FarmDetails>(`farms?farm=${encodeURIComponent(id)}`, { signal: controller.signal })
      .then(setTarget)
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error instanceof WorkspaceError && error.status === 401 && /^\d{1,16}$/.test(id)) {
          setLoginPath(`/login?next=farms&edit=${id}`);
        }
        setLoadError(error instanceof Error ? error.message : "Could not load the farm.");
      });
    return () => controller.abort();
  }, [id]);

  if (target === undefined) return (
    <main className="min-h-screen bg-[#F6F8F3] px-5 py-9 text-[#183B2A]">
      <div className="mx-auto max-w-2xl">
        <Link href="/dashboard" className="text-sm font-semibold underline">Back to dashboard</Link>
        {loadError ? <p role="alert" className="mt-4">{loadError}{" "}
          {loginPath && <Link href={loginPath} className="underline">Log in</Link>}
        </p> : <p role="status" className="mt-4">Loading form…</p>}
      </div>
    </main>
  );

  return <FarmEditor farm={target} />;
}

function selectValue(value: string | null | undefined, options: readonly string[]) {
  if (!value) return "";
  return options.find((option) => option.toLowerCase() === value.toLowerCase()) ?? value;
}

function FarmEditor({ farm }: { farm: FarmDetails | null }) {
  const saving = useRef(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [needLogin, setNeedLogin] = useState(false);

  async function saveFarm(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (saving.current) return;
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    saving.current = true;
    setBusy(true);
    setError("");
    setNeedLogin(false);
    try {
      const data = jsonRequest({ ...fields, area: fields.area ? Number(fields.area) : null });
      await workspaceRequest(farm ? `farms?farm=${farm.farm_id}` : "farms", {
        ...data, method: farm ? "PATCH" : "POST",
      });
      window.location.replace("/dashboard");
    } catch (failure) {
      setNeedLogin(failure instanceof WorkspaceError && failure.status === 401);
      setError(failure instanceof Error ? failure.message : "Could not save the farm.");
      saving.current = false;
      setBusy(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#F6F8F3] px-5 py-9 text-[#183B2A]">
      <div className="mx-auto max-w-2xl">
        <Link href="/dashboard" className="text-sm font-semibold underline">Back to dashboard</Link>
        <h1 className="mt-5 text-3xl font-semibold">{farm ? "Edit farm" : "Add a farm"}</h1>
        {!farm && <p className="mt-2 text-[#506b58]">Enter a name and location. You can save a farm before you know what you’ll plant.</p>}

        <form onSubmit={saveFarm} className="mt-6 rounded-2xl border border-[#E1E9DC] bg-white p-5 sm:p-7">
          <fieldset disabled={busy} className="space-y-5">
            <label className="block text-sm font-semibold">
              Farm name
              <input className={input} name="farmName" defaultValue={farm?.farm_name} maxLength={150} required />
            </label>
            <label className="block text-sm font-semibold">
              Location
              <input className={input} name="location" defaultValue={farm?.location} maxLength={150} required placeholder="Village, town, or district" />
            </label>
            <label className="block text-sm font-semibold">
              Area in acres (optional)
              <input className={input} name="area" defaultValue={farm?.area ?? ""} type="number" min="0.000001" max="1000000" step="any" />
            </label>
            <details open={Boolean(farm?.crop_name || farm?.soil_type || farm?.growing_season || farm?.intended_use)} className="rounded-xl border border-[#E1E9DC] p-4">
              <summary className="cursor-pointer text-sm font-semibold">Crop and soil details (optional)</summary>
              <div className="mt-4 grid gap-4 sm:grid-cols-2">
                <label className="block text-sm font-semibold">
                  Crop
                  <select className={input} name="cropName" defaultValue={selectValue(farm?.crop_name, cropList)}>
                    <option value="">Select crop</option>
                    {farm?.crop_name && !cropList.includes(selectValue(farm.crop_name, cropList)) &&
                      <option>{farm.crop_name}</option>}
                    {cropList.map((crop) => <option key={crop}>{crop}</option>)}
                  </select>
                </label>
                {optionalFields.map(({ name, label, options }) => {
                  const saved = name === "soilType" ? farm?.soil_type : name === "growingSeason" ? farm?.growing_season : farm?.intended_use;
                  const value = selectValue(saved, options);
                  return <label className="block text-sm font-semibold" key={name}>
                    {label}
                    <select className={input} name={name} defaultValue={value}>
                      <option value="">Select {label.toLowerCase()}</option>
                      {value && !options.includes(value) && <option>{value}</option>}
                      {options.map((option) => <option key={option}>{option}</option>)}
                    </select>
                  </label>;
                })}
              </div>
            </details>
            <button type="submit" className="rounded-xl bg-[#245C3A] px-5 py-3 text-sm font-semibold text-white disabled:opacity-60">
              {busy ? "Saving…" : farm ? "Save changes" : "Save farm"}
            </button>
          </fieldset>
          {error && <p role="alert" className="mt-4 text-sm text-red-700">
            {error} {needLogin && <Link href={farm ? `/login?next=farms&edit=${farm.farm_id}` : "/login?next=farms"} className="underline">Log in</Link>}
          </p>}
        </form>
      </div>
    </main>
  );
}
