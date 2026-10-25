
const stats = [
  { label: "Total Farms", value: "0", icon: "🌾", note: "Add your first farm" },
  { label: "Crop Records", value: "0", icon: "🌱", note: "Your saved crop data" },
  { label: "Predictions", value: "0", icon: "🧠", note: "AI analysis history" },
  { label: "Active Alerts", value: "0", icon: "🔔", note: "Farm notifications" },
];

const navigation = [
  { label: "Dashboard", href: "/dashboard", icon: "▦" },
  { label: "My Farms", href: "/farms", icon: "🌾" },
  { label: "Crop Intelligence", href: "/crop-intelligence", icon: "✳" },
  { label: "Analytics", href: "/analytics", icon: "▥" },
  { label: "Reports", href: "/reports", icon: "▤" },
  { label: "Profile", href: "/profile", icon: "◎" },
];

export default function DashboardPage() {
  return (
    <main className="min-h-screen bg-[#F6F8F3] text-[#183B2A] md:flex">
      <aside className="flex w-full shrink-0 flex-col border-b border-[#E1E9DC] bg-white p-5 md:min-h-screen md:w-64 md:border-b-0 md:border-r">
        <a href="/" className="flex items-center gap-2 text-xl font-bold">
          <span className="rounded-xl bg-[#245C3A] p-2 text-white">🌿</span>
          Crop<span className="-ml-2 text-[#43834F]">Sentry</span>
        </a>

        <p className="mb-3 mt-9 text-xs font-semibold uppercase tracking-widest text-[#8A9A8B]">
          Workspace
        </p>

        <nav className="grid grid-cols-2 gap-2 md:grid-cols-1">
          {navigation.map((item, index) => (
            <a
              key={item.label}
              href={item.href}
              className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition hover:bg-[#EDF3E9] ${
                index === 0
                  ? "bg-[#E8F1E3] text-[#245C3A]"
                  : "text-[#667568]"
              }`}
            >
              <span className="text-lg">{item.icon}</span>
              {item.label}
            </a>
          ))}
        </nav>

        <div className="mt-6 rounded-2xl bg-[#F3F7EF] p-4 md:mt-auto">
          <p className="font-semibold">Your farm journey</p>
          <p className="mt-2 text-sm leading-6 text-[#6B7A6D]">
            Add your farm details to begin exploring crop insights.
          </p>
          <a
            href="/farms"
            className="mt-4 inline-block rounded-lg bg-[#245C3A] px-4 py-2 text-sm font-semibold text-white hover:bg-[#19482D]"
          >
            Add a farm →
          </a>
        </div>
      </aside>

      <section className="min-w-0 flex-1 px-5 py-7 sm:px-8 lg:px-10">
        <header className="flex flex-col justify-between gap-4 border-b border-[#E2E9DE] pb-6 sm:flex-row sm:items-center">
          <div>
            <p className="text-sm text-[#758576]">Workspace / Overview</p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight">
              Farm dashboard
            </h1>
            <p className="mt-2 text-sm text-[#6B7A6D]">
              Welcome to your CropSentry workspace.
            </p>
          </div>

          <a
            href="/farms"
            className="inline-flex items-center justify-center rounded-xl bg-[#245C3A] px-5 py-3 text-sm font-semibold text-white hover:bg-[#19482D]"
          >
            + Add farm
          </a>
        </header>

        <div className="mt-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat) => (
            <article
              key={stat.label}
              className="rounded-2xl border border-[#E2E9DE] bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-[#718072]">{stat.label}</p>
                <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#EDF4E8] text-xl">
                  {stat.icon}
                </span>
              </div>
              <p className="mt-5 text-3xl font-semibold">{stat.value}</p>
              <p className="mt-2 text-xs text-[#819082]">{stat.note}</p>
            </article>
          ))}
        </div>

        <div className="mt-8 grid gap-6 xl:grid-cols-3">
          <section className="rounded-2xl border border-[#E2E9DE] bg-white p-6 xl:col-span-2">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-lg font-semibold">Crop intelligence</h2>
                <p className="mt-1 text-sm text-[#718072]">
                  Your latest crop analysis will appear here.
                </p>
              </div>
              <span className="rounded-full bg-[#F0F3ED] px-3 py-1.5 text-xs font-medium text-[#697869]">
                Awaiting data
              </span>
            </div>

            <div className="mt-6 flex min-h-52 flex-col items-center justify-center rounded-2xl border border-dashed border-[#D7E2D2] bg-[#FAFCF8] px-5 text-center">
              <span className="text-4xl">🌿</span>
              <h3 className="mt-4 font-semibold">Your crop insights start here</h3>
              <p className="mt-2 max-w-md text-sm leading-6 text-[#718072]">
                Add farm information first. Once the prediction service is
                connected, its results can be displayed in this section.
              </p>
              <a
                href="/farms"
                className="mt-5 text-sm font-semibold text-[#347347] hover:underline"
              >
                Enter farm details →
              </a>
            </div>
          </section>

          <section className="rounded-2xl border border-[#E2E9DE] bg-white p-6">
            <h2 className="text-lg font-semibold">Recent activity</h2>
            <p className="mt-1 text-sm text-[#718072]">
              Your latest actions
            </p>

            <div className="mt-6 rounded-xl bg-[#FAFCF8] p-5 text-center">
              <span className="text-3xl">📋</span>
              <p className="mt-3 text-sm font-medium">No activity yet</p>
              <p className="mt-2 text-sm leading-6 text-[#718072]">
                Farm entries and completed analyses will appear here.
              </p>
            </div>

            <a
              href="/farms"
              className="mt-5 block text-center text-sm font-semibold text-[#347347] hover:underline"
            >
              Start with your first farm →
            </a>
          </section>
        </div>

        <footer className="mt-8 border-t border-[#E2E9DE] py-5 text-sm text-[#819082]">
          CropSentry · Farm intelligence workspace
        </footer>
      </section>
    </main>
  );
}
