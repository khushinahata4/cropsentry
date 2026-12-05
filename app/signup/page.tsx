import Link from "next/link";
import { AccountForm } from "../components/account-form";

export default function SignupPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#F8FAF5] px-5 py-12 text-[#183B2A]">
      <div className="w-full max-w-md">
        <Link
          href="/"
          className="mb-8 flex items-center justify-center gap-2 text-2xl font-bold"
        >
          <span className="rounded-xl bg-[#245C3A] p-2 text-white">🌿</span>
          Crop<span className="-ml-2 text-[#43834F]">Sentry</span>
        </Link>

        <div className="rounded-3xl border border-[#E1E9DC] bg-white p-7 shadow-xl shadow-green-950/5 sm:p-9">
          <h1 className="text-3xl font-semibold">Create your account</h1>
          <p className="mt-2 text-sm leading-6 text-[#6B7A6D]">
            Get started with smarter crop monitoring and farm insights.
          </p>

          <AccountForm register>
            <div>
              <label htmlFor="name" className="mb-2 block text-sm font-medium">
                Full name
              </label>
              <input
                id="name"
                name="name"
                type="text"
                autoComplete="name"
                placeholder="Enter your full name"
                required
                className="w-full rounded-xl border border-[#D8E2D4] px-4 py-3 outline-none transition focus:border-[#43834F] focus:ring-2 focus:ring-[#43834F]/15"
              />
            </div>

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
                autoComplete="new-password"
                minLength={8}
                placeholder="At least 8 characters"
                required
                className="w-full rounded-xl border border-[#D8E2D4] px-4 py-3 outline-none transition focus:border-[#43834F] focus:ring-2 focus:ring-[#43834F]/15"
              />
            </div>

            <button
              type="submit"
              className="w-full rounded-xl bg-[#245C3A] py-3.5 font-semibold text-white transition hover:bg-[#19482D]"
            >
              Create account
            </button>
          </AccountForm>

          <p className="mt-6 text-center text-sm text-[#6B7A6D]">
            Already have an account?{" "}
            <a
              href="/login"
              className="font-semibold text-[#347347] hover:underline"
            >
              Log in
            </a>
          </p>

          <Link
            href="/"
            className="mt-5 block text-center text-sm text-[#6B7A6D] hover:underline"
          >
            ← Back to home
          </Link>
        </div>
      </div>
    </main>
  );
}
