"use client";

import { useState, type FormEvent, type ReactNode } from "react";
import { jsonRequest, workspaceRequest, WorkspaceError } from "../../lib/workspace";

export function AccountForm({ register = false, children }: { register?: boolean; children: ReactNode }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    setBusy(true);
    setError("");
    const values = new FormData(event.currentTarget);
    try {
      await workspaceRequest(register ? "register" : "session", jsonRequest(Object.fromEntries(values)));
      try {
        await workspaceRequest("session");
      } catch (failure) {
        if (failure instanceof WorkspaceError && failure.status === 401) {
          setError(register
            ? "Your account was created, but this browser blocked the session. Open CropSentry directly in a browser tab and log in."
            : "This browser blocked the session. Open CropSentry directly in a browser tab and log in.");
          setBusy(false);
          return;
        }
        throw failure;
      }
      const params = new URLSearchParams(window.location.search);
      const edit = params.get("edit");
      const farmsPath = edit && /^\d{1,16}$/.test(edit) ? `/farms?edit=${edit}` : "/farms";
      window.location.replace(params.get("next") === "farms" ? farmsPath : "/dashboard");
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "Account request failed.");
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="mt-8">
      <fieldset disabled={busy} className="space-y-5 disabled:opacity-60">
        {children}
      </fieldset>
      {busy && <p role="status" className="mt-3 text-sm">Please wait…</p>}
      {error && <p role="alert" className="mt-3 text-sm text-red-700">{error}</p>}
    </form>
  );
}
