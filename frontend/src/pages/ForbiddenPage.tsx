import { Link } from "react-router-dom";
import { ShieldAlert } from "lucide-react";

export default function ForbiddenPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 p-6">
      <div className="max-w-md text-center">
        <ShieldAlert
          className="mx-auto text-emerald-600"
          size={64}
        />

        <h1 className="mt-5 text-5xl font-bold">403</h1>

        <h2 className="mt-3 text-xl font-semibold">
          Access denied
        </h2>

        <p className="mt-3 text-slate-500">
          You do not have permission to access this page.
        </p>

        <Link
          to="/"
          className="mt-6 inline-block rounded-xl bg-emerald-600 px-6 py-3 text-white"
        >
          Back to dashboard
        </Link>
      </div>
    </main>
  );
}
