import { useState } from "react";
import { Link } from "react-router-dom";
import { LogOut, ShieldCheck } from "lucide-react";
import { useAuth } from "../hooks/useAuth";

export default function UserMenu() {
  const { user, signOut } = useAuth();

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  if (!user) return null;

  const isAdmin = user.roles.some(
    (role) => ["ADMIN", "SUPERADMIN"].includes(role),
  );

  async function handleLogout() {
    setBusy(true);
    setError("");

    try {
      await signOut();
    } catch {
      setError("Logout failed. Please retry.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-wrap items-center gap-4">

      {isAdmin && (
        <Link
          to="/admin/users"
          className="flex items-center gap-2 text-sm text-emerald-700"
        >
          <ShieldCheck size={18} />
          Administration
        </Link>
      )}

      <div className="text-right">
        <p className="text-sm font-semibold text-slate-900">
          {user.full_name}
        </p>

        <p className="text-xs text-slate-500">
          {user.roles.join(", ")}
        </p>
      </div>

      <div className="flex h-10 w-10 items-center justify-center rounded-full bg-emerald-100 font-semibold text-emerald-700">
        {user.full_name.charAt(0).toUpperCase()}
      </div>

      <button
        type="button"
        aria-label="Sign out"
        disabled={busy}
        onClick={handleLogout}
        className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
      >
        <LogOut size={20} />
      </button>

      {error && (
        <span role="alert" className="text-xs text-red-600">
          {error}
        </span>
      )}
    </div>
  );
}
