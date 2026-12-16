import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";

import {
  BrainCircuit,
  Eye,
  EyeOff,
  Mail,
  LockKeyhole,
  UserRound,
  ShieldCheck,
  ChartNoAxesCombined,
  Database,
  ArrowRight,
} from "lucide-react";

import { useAuth } from "../hooks/useAuth";

export default function LoginPage() {
  const { user, loading, signIn, signUp } = useAuth();

  const navigate = useNavigate();

  const [registering, setRegistering] = useState(false);
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        Loading DataMind AI...
      </div>
    );
  }

  if (user) {
    return <Navigate to="/" replace />;
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();

    setSubmitting(true);
    setError("");

    try {
      if (registering) {
        await signUp({
          email,
          full_name: fullName,
          password,
        });
      } else {
        await signIn({ email, password });
      }

      navigate("/", { replace: true });
    } catch {
      setError(
        registering
          ? "Registration failed. Check your details or use another email."
          : "Unable to sign in. Check your credentials and connection.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  const inputClass =
    "w-full rounded-xl border border-slate-200 bg-white py-3 pl-11 pr-4 text-sm outline-none transition focus:border-emerald-500 focus:ring-4 focus:ring-emerald-50";

  return (
    <main className="grid min-h-screen bg-slate-50 lg:grid-cols-2">

      <section className="relative hidden overflow-hidden bg-gradient-to-br from-emerald-950 via-emerald-800 to-emerald-600 p-12 text-white lg:flex lg:flex-col lg:justify-between">

        <div className="absolute -right-32 -top-32 h-96 w-96 rounded-full border border-white/10" />
        <div className="absolute -bottom-32 -left-32 h-96 w-96 rounded-full bg-white/5" />

        <div className="relative flex items-center gap-3">
          <div className="rounded-2xl bg-white/15 p-3">
            <BrainCircuit size={32} />
          </div>

          <div>
            <h1 className="text-2xl font-bold">
              DataMind AI
            </h1>

            <p className="text-sm text-emerald-200">
              Intelligence Platform
            </p>
          </div>
        </div>

        <div className="relative max-w-xl">
          <span className="rounded-full border border-white/20 px-4 py-2 text-xs font-medium">
            INTELLIGENT BUSINESS ANALYTICS
          </span>

          <h2 className="mt-8 text-5xl font-bold leading-tight xl:text-6xl">
            Turn your data into intelligence.
          </h2>

          <p className="mt-6 text-lg leading-relaxed text-emerald-100">
            Analyze business data, train machine learning
            models, forecast trends and discover insights
            with artificial intelligence.
          </p>

          <div className="mt-10 rounded-3xl border border-white/15 bg-white/10 p-6 backdrop-blur">
            <div className="mb-6 flex items-center gap-3">
              <ChartNoAxesCombined size={22} />

              <div>
                <p className="font-semibold">
                  Business Intelligence
                </p>

                <p className="text-xs text-emerald-200">
                  Illustrative analytics preview
                </p>
              </div>
            </div>

            <div className="flex h-36 items-end gap-3">
              {[35, 52, 44, 68, 59, 83, 100].map(
                (height, index) => (
                  <div
                    key={index}
                    className="flex-1 rounded-t-lg bg-emerald-300/80"
                    style={{ height: `${height}%` }}
                  />
                ),
              )}
            </div>
          </div>

          <div className="mt-8 flex flex-wrap gap-6 text-sm text-emerald-100">
            <span className="flex items-center gap-2">
              <Database size={17} />
              Data Analytics
            </span>

            <span className="flex items-center gap-2">
              <BrainCircuit size={17} />
              Machine Learning
            </span>

            <span className="flex items-center gap-2">
              <ShieldCheck size={17} />
              Secure Workspace
            </span>
          </div>
        </div>

        <p className="relative text-sm text-emerald-200">
          DataMind AI - Intelligent Analytics Platform
        </p>
      </section>

      <section className="flex items-center justify-center p-6 sm:p-12">

        <div className="w-full max-w-md">

          <div className="mb-8 flex items-center gap-3 lg:hidden">
            <div className="rounded-xl bg-emerald-600 p-3 text-white">
              <BrainCircuit size={28} />
            </div>

            <h1 className="text-xl font-bold">
              DataMind AI
            </h1>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm sm:p-10">

            <div className="mb-6 inline-flex rounded-2xl bg-emerald-50 p-3 text-emerald-600">
              <ShieldCheck size={28} />
            </div>

            <h2 className="text-3xl font-bold text-slate-900">
              {registering
                ? "Create account"
                : "Welcome back"}
            </h2>

            <p className="mt-2 text-sm text-slate-500">
              {registering
                ? "Start your intelligent analytics journey."
                : "Sign in to your intelligent workspace."}
            </p>

            {error && (
              <div
                role="alert"
                className="mt-5 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700"
              >
                {error}
              </div>
            )}

            <form
              onSubmit={handleSubmit}
              className="mt-7 space-y-5"
            >
              {registering && (
                <div>
                  <label
                    htmlFor="full-name"
                    className="mb-2 block text-sm font-medium"
                  >
                    Full name
                  </label>

                  <div className="relative">
                    <UserRound
                      className="absolute left-4 top-3.5 text-slate-400"
                      size={17}
                    />

                    <input
                      id="full-name"
                      className={inputClass}
                      value={fullName}
                      onChange={(e) =>
                        setFullName(e.target.value)
                      }
                      minLength={2}
                      maxLength={150}
                      autoComplete="name"
                      required
                    />
                  </div>
                </div>
              )}

              <div>
                <label
                  htmlFor="email"
                  className="mb-2 block text-sm font-medium"
                >
                  Email address
                </label>

                <div className="relative">
                  <Mail
                    className="absolute left-4 top-3.5 text-slate-400"
                    size={17}
                  />

                  <input
                    id="email"
                    type="email"
                    className={inputClass}
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) =>
                      setEmail(e.target.value)
                    }
                    autoComplete="email"
                    required
                  />
                </div>
              </div>

              <div>
                <label
                  htmlFor="password"
                  className="mb-2 block text-sm font-medium"
                >
                  Password
                </label>

                <div className="relative">
                  <LockKeyhole
                    className="absolute left-4 top-3.5 text-slate-400"
                    size={17}
                  />

                  <input
                    id="password"
                    type={showPassword ? "text" : "password"}
                    className={`${inputClass} pr-12`}
                    placeholder="Enter your password"
                    value={password}
                    onChange={(e) =>
                      setPassword(e.target.value)
                    }
                    minLength={registering ? 12 : 1}
                    maxLength={128}
                    autoComplete={
                      registering
                        ? "new-password"
                        : "current-password"
                    }
                    required
                  />

                  <button
                    type="button"
                    aria-label={
                      showPassword
                        ? "Hide password"
                        : "Show password"
                    }
                    onClick={() =>
                      setShowPassword(!showPassword)
                    }
                    className="absolute right-4 top-3.5 text-slate-400"
                  >
                    {showPassword
                      ? <EyeOff size={18} />
                      : <Eye size={18} />}
                  </button>
                </div>

                {registering && (
                  <p className="mt-2 text-xs text-slate-500">
                    Use at least 12 characters.
                  </p>
                )}
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-600 py-3.5 font-semibold text-white transition hover:bg-emerald-700 disabled:opacity-60"
              >
                {submitting
                  ? "Please wait..."
                  : registering
                    ? "Create account"
                    : "Sign in"}

                {!submitting && <ArrowRight size={18} />}
              </button>
            </form>

            <div className="mt-6 text-center text-sm text-slate-500">
              {registering
                ? "Already have an account? "
                : "New to DataMind AI? "}

              <button
                type="button"
                disabled={submitting}
                className="font-semibold text-emerald-600"
                onClick={() => {
                  setRegistering(!registering);
                  setError("");
                  setPassword("");
                }}
              >
                {registering
                  ? "Sign in"
                  : "Create account"}
              </button>
            </div>
          </div>

          <p className="mt-6 text-center text-xs text-slate-400">
            Secure authentication - DataMind AI
          </p>
        </div>
      </section>
    </main>
  );
}
