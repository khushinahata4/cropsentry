"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { workspaceRequest, WorkspaceError, type Workspace } from "../../lib/workspace";

export default function DashboardPage() {
  const [workspace, setWorkspace] = useState<Workspace>();
  const [error, setError] = useState("");
  const [signedOut, setSignedOut] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    workspaceRequest<Workspace>("farms", { signal: controller.signal })
      .then(setWorkspace)
      .catch((failure) => {
        if (controller.signal.aborted) return;
        if (failure instanceof WorkspaceError && failure.status === 401) setSignedOut(true);
        else setError(failure instanceof Error ? failure.message : "Could not load your farms.");
      });
    return () => controller.abort();
  }, []);

  async function signOut() {
    try {
      await workspaceRequest("session", { method: "DELETE" });
      setWorkspace(undefined);
      window.location.replace("/login");
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "Could not sign out.");
    }
  }

  const card = "rounded-3xl border border-[#E1E9DC] bg-white p-5 shadow-xl shadow-green-950/5 sm:p-7";
  const primary = "inline-flex items-center rounded-xl bg-[#245C3A] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[#19482D]";

  return (
    <main className="min-h-screen bg-[#F8FAF5] px-5 py-10 text-[#183B2A] sm:py-12">
      <div className="mx-auto max-w-xl space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <Link href="/" className="flex items-center gap-2 text-xl font-bold tracking-tight">
            <span aria-hidden="true" className="rounded-xl bg-[#245C3A] p-2 text-white">🌿</span>
            <span>Crop<span className="text-[#43834F]">Sentry</span></span>
          </Link>
          {workspace && <button type="button" onClick={() => void signOut()} className="text-sm font-medium text-[#347347] underline">Sign out</button>}
        </div>

        <header>
          <h1 className="text-3xl font-semibold tracking-tight">Farm dashboard</h1>
          {workspace && <p className="mt-2 text-sm text-[#5C6F60]">Welcome, {workspace.name}.</p>}
        </header>

        <section aria-labelledby="farms-heading" className={card}>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 id="farms-heading" className="text-xl font-semibold">Farms</h2>
            {workspace && <Link href="/farms" className={primary}>Add a farm</Link>}
          </div>
          {error && <p role="alert" className="mt-4 text-sm text-red-700">{error}</p>}
          {signedOut && <p className="mt-4 text-sm"><Link href="/login" className="font-semibold underline">Log in</Link> to view your farms, or <Link href="/signup" className="font-semibold underline">create an account</Link>.</p>}
          {!workspace && !error && !signedOut && <p role="status" className="mt-4 text-sm">Loading your farms…</p>}
          {workspace && (workspace.farms.length ? (
            <ul className="mt-4 divide-y divide-[#E1E9DC] border-t border-[#E1E9DC]">
              {workspace.farms.map((farm) => (
                <li key={farm.farm_id} className="flex items-start justify-between gap-3 py-4 last:pb-0">
                  <div className="min-w-0">
                    <div className="flex items-baseline gap-2">
                      {farm.updated_at && (
                        <span role="img" aria-label="Updated farm" title="Updated farm" className="relative -top-px size-2 shrink-0 rounded-full bg-green-600" />
                      )}
                      <h3 className="break-words font-semibold">{farm.farm_name}</h3>
                    </div>
                    <p className="mt-1 break-words text-sm text-[#506b58]">{farm.location}{farm.area === null ? "" : ` · ${farm.area} acres`}</p>
                    {farm.crops && <p className="mt-1 break-words text-sm text-[#506b58]">{farm.crops}</p>}
                  </div>
                  <Link href={`/farms?edit=${farm.farm_id}`} aria-label={`Edit ${farm.farm_name}`}
                    className="shrink-0 rounded-lg border border-[#D7E3D6] px-3 py-1.5 text-sm font-semibold text-[#245C3A] hover:bg-[#EDF4EB]">
                    Edit
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <div className="mt-4 text-sm text-[#506b58]">
              <p>You haven’t saved a farm yet.</p>
              <Link href="/farms" className="mt-2 inline-block font-semibold text-[#245C3A] underline">Add your first farm</Link>
            </div>
          ))}
        </section>

        <section aria-labelledby="intelligence-heading" className={card}>
          <h2 id="intelligence-heading" className="text-xl font-semibold">Crop Intelligence</h2>
          <p className="mt-2 text-sm text-[#506b58]">Review a soil moisture forecast.</p>
          <Link href="/crop-intelligence" className="mt-4 inline-block text-sm font-semibold text-[#245C3A] underline">Open Crop Intelligence</Link>
        </section>

        <section aria-labelledby="ai-heading" className={card}>
          <h2 id="ai-heading" className="text-xl font-semibold">CropSentry AI</h2>
          <p className="mt-2 text-sm text-[#506b58]">Ask a farming question or upload a leaf photo.</p>
          <Link href="/ask" className="mt-4 inline-block text-sm font-semibold text-[#245C3A] underline">Ask CropSentry</Link>
        </section>
      </div>
    </main>
  );
}
