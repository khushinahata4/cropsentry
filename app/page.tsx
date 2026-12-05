import Link from "next/link";

const features = [
  {
    icon: "🌱",
    title: "Crop Health Monitoring",
    description:
      "Record crop conditions and understand your farm using the information you provide.",
  },
  {
    icon: "🧠",
    title: "AI-Powered Insights",
    description:
      "Use machine learning to identify potential crop water stress and support better decisions.",
  },
  {
    icon: "📊",
    title: "Farm Analytics",
    description:
      "Explore crop records, prediction history and farm-condition trends in one place.",
  },
];

const steps = [
  {
    number: "01",
    title: "Enter your farm data",
    description:
      "Provide your crop details and available soil and weather information.",
  },
  {
    number: "02",
    title: "Analyze with AI",
    description:
      "The trained machine learning model analyzes your submitted information.",
  },
  {
    number: "03",
    title: "Explore insights",
    description:
      "View predictions and recommendations on your CropSentry dashboard.",
  },
];

export default function Home() {
  return (
    <main className="min-h-screen bg-[#F8FAF5] text-[#183B2A]">
      <header className="border-b border-[#E5EBDD]">
        <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <Link href="/" className="flex items-center gap-2 text-xl font-bold">
            <span className="rounded-xl bg-[#245C3A] p-2 text-white">🌿</span>
            Crop<span className="-ml-2 text-[#43834F]">Sentry</span>
          </Link>

          <div className="hidden items-center gap-7 text-sm text-[#587061] md:flex">
            <a href="#features" className="hover:text-green-800">
              Features
            </a>
            <a href="#how-it-works" className="hover:text-green-800">
              How it works
            </a>
            <a href="#about" className="hover:text-green-800">
              About
            </a>
          </div>

          <div className="flex items-center gap-3">
            <a
              href="/login"
              className="hidden rounded-xl px-4 py-2 font-semibold sm:inline-block"
            >
              Log in
            </a>
            <a
              href="/signup"
              className="rounded-xl bg-[#245C3A] px-5 py-3 text-sm font-semibold text-white hover:bg-[#19482D]"
            >
              Get started →
            </a>
          </div>
        </nav>
      </header>

      <section className="mx-auto grid max-w-7xl items-center gap-12 px-6 py-20 lg:grid-cols-2 lg:py-28">
        <div>
          <p className="mb-7 inline-flex items-center gap-2 rounded-full border border-[#D7E7D3] bg-white px-4 py-2 text-sm text-[#386C43]">
            <span className="h-2 w-2 rounded-full bg-green-600" />
            Smarter decisions for modern farming
          </p>

          <h1 className="text-5xl font-semibold leading-tight tracking-tight sm:text-6xl">
            Every crop has a story.
            <span className="mt-2 block text-[#4D8B55]">
              Let data guide it.
            </span>
          </h1>

          <p className="mt-6 max-w-xl text-lg leading-8 text-[#647568]">
            Understand crop conditions, identify potential water stress, and
            make informed farming decisions with AI-powered insights.
          </p>

          <div className="mt-9 flex flex-wrap gap-4">
            <Link
              href="/ask"
              className="rounded-xl bg-[#245C3A] px-6 py-4 font-semibold text-white shadow-lg hover:bg-[#19482D]"
            >
              Ask CropSentry
            </Link>
            <a
              href="/signup"
              className="rounded-xl border border-[#D8E2D4] bg-white px-6 py-4 font-semibold hover:bg-[#EDF3E9]"
            >
              Explore CropSentry →
            </a>
            <a
              href="#how-it-works"
              className="rounded-xl border border-[#D8E2D4] bg-white px-6 py-4 font-semibold hover:bg-[#EDF3E9]"
            >
              See how it works
            </a>
          </div>

          <div className="mt-8 flex flex-wrap gap-5 text-sm text-[#647568]">
            <span>✓ Simple data entry</span>
            <span>✓ AI-driven analysis</span>
            <span>✓ Clear insights</span>
          </div>
        </div>

        <div className="rounded-[2rem] border border-[#DFE9DA] bg-[#E8F0E2] p-5 shadow-xl sm:p-7">
          <div className="rounded-xl bg-white p-4">
            <p className="text-xs font-semibold tracking-widest text-[#788879]">
              CROPSENTRY OVERVIEW
            </p>
            <h2 className="mt-2 text-xl font-semibold">
              Your farm, at a glance
            </h2>
          </div>

          <div className="relative mt-4 flex min-h-64 items-center justify-center overflow-hidden rounded-2xl bg-gradient-to-br from-[#BCD7A9] via-[#88B578] to-[#477A49]">
            <div className="grid grid-cols-5 gap-3">
              {Array.from({ length: 25 }, (_, index) => (
                <div
                  key={index}
                  className="flex h-12 w-8 items-center justify-center rounded-t-full rounded-b-lg bg-[#245C3A]/80 text-lg text-[#D8E9B7] sm:w-10"
                >
                  ✦
                </div>
              ))}
            </div>

            <div className="absolute bottom-4 left-4 rounded-xl bg-white p-3 shadow-lg">
              <p className="text-xs text-[#647568]">Farm intelligence</p>
              <p className="mt-1 font-semibold">Insights that matter</p>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-2 gap-3">
            <div className="rounded-xl bg-white p-4">
              <p className="text-sm text-[#788879]">Crop monitoring</p>
              <p className="mt-2 font-semibold">Data-driven</p>
            </div>
            <div className="rounded-xl bg-white p-4">
              <p className="text-sm text-[#788879]">AI insights</p>
              <p className="mt-2 font-semibold">Actionable</p>
            </div>
          </div>

          <p className="mt-3 text-xs text-[#647568]">
            Illustrative preview — no live farm data connected yet.
          </p>
        </div>
      </section>

      <section id="features" className="border-y border-[#E6EDE1] bg-white py-20">
        <div className="mx-auto max-w-7xl px-6">
          <p className="text-sm font-bold uppercase tracking-widest text-[#52865A]">
            What CropSentry offers
          </p>
          <h2 className="mt-4 text-3xl font-semibold sm:text-4xl">
            Better information. Smarter farming.
          </h2>
          <p className="mt-4 max-w-2xl leading-7 text-[#6B7A6D]">
            A digital workspace that turns available farm information into
            useful insights.
          </p>

          <div className="mt-12 grid gap-5 md:grid-cols-3">
            {features.map((feature) => (
              <article
                key={feature.title}
                className="rounded-2xl border border-[#E4EBDD] bg-[#FBFCF9] p-7 transition hover:-translate-y-1 hover:shadow-lg"
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#E8F1E3] text-2xl">
                  {feature.icon}
                </div>
                <h3 className="mt-6 text-xl font-semibold">{feature.title}</h3>
                <p className="mt-3 leading-7 text-[#6B7A6D]">
                  {feature.description}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section id="how-it-works" className="py-20">
        <div className="mx-auto max-w-7xl px-6">
          <div className="text-center">
            <p className="text-sm font-bold uppercase tracking-widest text-[#52865A]">
              Simple by design
            </p>
            <h2 className="mt-4 text-3xl font-semibold sm:text-4xl">
              From farm data to useful insights
            </h2>
          </div>

          <div className="mt-12 grid gap-8 md:grid-cols-3">
            {steps.map((step) => (
              <article key={step.number} className="text-center">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-[#E5EFDF] font-bold text-[#32663D]">
                  {step.number}
                </div>
                <h3 className="mt-5 text-lg font-semibold">{step.title}</h3>
                <p className="mx-auto mt-3 max-w-sm leading-7 text-[#6B7A6D]">
                  {step.description}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section id="about" className="px-6 pb-20">
        <div className="mx-auto max-w-7xl rounded-[2rem] bg-[#204C32] px-8 py-12 text-white sm:px-12 sm:py-16">
          <h2 className="max-w-2xl text-3xl font-semibold sm:text-4xl">
            Make every farming decision more informed.
          </h2>
          <p className="mt-4 max-w-2xl leading-7 text-[#D2E1D2]">
            Bring your farm information together and explore what your data can
            tell you.
          </p>
          <a
            href="/signup"
            className="mt-7 inline-block rounded-xl bg-white px-6 py-4 font-semibold text-[#204C32] hover:bg-[#E9F2E5]"
          >
            Get started →
          </a>
        </div>
      </section>

      <footer className="border-t border-[#E5EBDD] bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-6 py-7 text-sm text-[#708071] sm:flex-row sm:justify-between">
          <Link href="/" className="font-bold text-[#245C3A]">
            CropSentry 🌿
          </Link>
          <p>Helping farmers make more informed decisions.</p>
          <p>© 2026 CropSentry</p>
        </div>
      </footer>
    </main>
  );
}
