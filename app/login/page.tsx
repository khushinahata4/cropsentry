import Link from "next/link";
import { AccountForm } from "../components/account-form";

export default function LoginPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#F8FAF5] px-5 py-12 text-[#183B2A]">
      <div className="w-full max-w-md">
        <Link href="/" className="mb-8 flex items-center justify-center gap-2 text-2xl font-bold">
          <span className="rounded-xl bg-[#245C3A] p-2 text-white">🌿</span>
          Crop<span className="-ml-2 text-[#43834F]">Sentry</span>
        </Link>

        <div className="rounded-3xl border border-[#E1E9DC] bg-white p-7 shadow-xl shadow-green-950/5 sm:p-9">
          <h1 className="text-3xl font-semibold">Welcome back</h1>
          <p className="mt-2 text-sm leading-6 text-[#6B7A6D]">
            Log in to access your farm insights and crop monitoring dashboard.
          </p>

          <AccountForm>
            <div>
              <label htmlFor="email" className="mb-2 block text-sm font-medium">
                Email address
              </label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                placeholder="you@example.com"
                required
                className="w-full rounded-xl border border-[#D8E2D4] px-4 py-3 outline-none transition focus:border-[#43834F] focus:ring-2 focus:ring-[#43834F]/15"
              />
            </div>

            <div>
              <label htmlFor="password" className="mb-2 block text-sm font-medium">
                Password
              </label>
              <input
                id="password"
                name="password"
                maxLength={128}
                type="password"
                autoComplete="current-password"
                placeholder="Enter your password"
                required
                className="w-full rounded-xl border border-[#D8E2D4] px-4 py-3 outline-none transition focus:border-[#43834F] focus:ring-2 focus:ring-[#43834F]/15"
              />
            </div>

            <button
              type="submit"
              className="w-full rounded-xl bg-[#245C3A] py-3.5 font-semibold text-white transition hover:bg-[#19482D]"
            >
              Log in
            </button>
          </AccountForm>

          <p className="mt-6 text-center text-sm text-[#6B7A6D]">
            Don&apos;t have an account?{" "}
            <a href="/signup" className="font-semibold text-[#347347] hover:underline">
              Sign up
            </a>
          </p>

          <Link href="/" className="mt-5 block text-center text-sm text-[#6B7A6D] hover:underline">
            ← Back to home
          </Link>
        </div>
      </div>
    </main>
  );
}
