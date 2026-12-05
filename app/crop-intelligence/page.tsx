import Link from "next/link";

export default function CropIntelligencePage() {
  return (
    <main className="min-h-screen bg-[#f6f8f1] px-5 py-12 text-[#183b2a]">
      <div className="mx-auto max-w-3xl">
        <Link href="/dashboard" className="text-sm font-semibold underline">Back to dashboard</Link>
        <h1 className="mt-7 text-4xl font-semibold">Crop Intelligence</h1>
        <p className="mt-3 max-w-xl">
          Review a next-day soil moisture forecast with Ask CropSentry. The Bengaluru-area pilot uses
          two consecutive days of soil and weather data and checks the result before explaining it.
        </p>
        <Link href="/ask/soil" className="mt-6 inline-block rounded-xl bg-[#245c3a] px-5 py-3 font-semibold text-white">
          Review a soil forecast
        </Link>
      </div>
    </main>
  );
}
