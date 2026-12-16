import api from "../services/api";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import DatabaseStatus from "../components/DatabaseStatus";
import {
  Database,
  BrainCircuit,
  TrendingUp,
  Activity,
  Server,
  RefreshCw,
} from "lucide-react";

import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import { useHealth } from "../hooks/useHealth";

const cards = [
  {
    label: "Datasets",
    value: "0",
    icon: Database,
    description: "Awaiting data ingestion",
  },
  {
    label: "ML Models",
    value: "0",
    icon: BrainCircuit,
    description: "Awaiting model training",
  },
  {
    label: "Predictions",
    value: "0",
    icon: TrendingUp,
    description: "No predictions generated",
  },
  {
    label: "Experiments",
    value: "0",
    icon: Activity,
    description: "No active experiments",
  },
];

export default function DashboardPage() {
  const queryClient = useQueryClient();
  const overview = useQuery({queryKey:["overview"],queryFn:async()=> (await api.get<{datasets:number;models:number;predictions:number;experiments:number;workspaces:{name:string;datasets:number}[]}>("/overview")).data});
  const counts = [overview.data?.datasets,overview.data?.models,overview.data?.predictions,overview.data?.experiments];
  const {
    data,
    isPending,
    isError,
    isFetching,
    refetch,
  } = useHealth();

  const connected =
    !isError && data?.status === "healthy";

  return (
    <div className="space-y-7">

      <section className="premium-hero">

        <p className="text-sm font-medium text-emerald-100">
          DATAMIND AI WORKSPACE
        </p>

        <h2 className="mt-3 text-3xl font-bold lg:text-4xl">
          Intelligent Business Analytics
        </h2>

        <p className="mt-3 max-w-2xl text-emerald-100">
          Transform business data into meaningful insights,
          machine learning predictions and intelligent decisions.
        </p>

        <div className="mt-5 inline-flex items-center gap-2
          rounded-full bg-white/15 px-4 py-2 text-sm">
          <span className={`h-2 w-2 rounded-full ${
            connected ? "bg-green-300" : "bg-amber-300"
          }`} />

          {isPending
            ? "Connecting to backend..."
            : connected
              ? "Backend connected"
              : "Backend unavailable"}
        </div>
      </section>

      <section className="grid grid-cols-1 gap-5
        sm:grid-cols-2 xl:grid-cols-4">

        {cards.map((card, index) => {
          const Icon = card.icon;

          return (
            <article
              key={card.label}
              className="rounded-2xl border border-slate-200
                bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-slate-500">
                  {card.label}
                </p>

                <div className="rounded-xl bg-emerald-50
                  p-3 text-emerald-600">
                  <Icon size={22} />
                </div>
              </div>

              <p className="mt-3 text-3xl font-bold">
                {counts[index] ?? "—"}
              </p>

              <p className="mt-2 text-xs text-slate-500">
                {overview.isError ? "Unable to load" : "Accessible workspaces"}
              </p>
            </article>
          );
        })}
      </section>

      <section className="grid grid-cols-1 gap-5 xl:grid-cols-3">

        <article className="rounded-2xl border border-slate-200
          bg-white p-6 shadow-sm xl:col-span-2">

          <div className="mb-6 flex flex-wrap items-center
            justify-between gap-3">
            <div>
              <h3 className="text-lg font-semibold">
                Datasets by workspace
              </h3>
              <p className="text-sm text-slate-500">
                Live dataset counts
              </p>
            </div>

            <span className="rounded-full bg-slate-100
              px-3 py-1 text-xs text-slate-600">
              Live data
            </span>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={overview.data?.workspaces ?? []}>
                <defs>
                  <linearGradient
                    id="revenueGradient"
                    x1="0" y1="0" x2="0" y2="1"
                  >
                    <stop
                      offset="5%"
                      stopColor="#10b981"
                      stopOpacity={0.3}
                    />
                    <stop
                      offset="95%"
                      stopColor="#10b981"
                      stopOpacity={0}
                    />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#e2e8f0"
                />

                <XAxis dataKey="name" />

                <YAxis
                  tickFormatter={(value) =>
                    `${Number(value)}`
                  }
                />

                <Tooltip />

                <Area
                  type="monotone"
                  dataKey="datasets"
                  stroke="#059669"
                  strokeWidth={3}
                  fill="url(#revenueGradient)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="rounded-2xl border border-slate-200
          bg-white p-6 shadow-sm">

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Server size={20} className="text-emerald-600" />
              <h3 className="font-semibold">System Status</h3>
            </div>

            <button
              aria-label="Refresh system status"
              disabled={isFetching}
              onClick={() => {
                void refetch();
                void overview.refetch();
                void queryClient.invalidateQueries({ queryKey: ["database-health"] });
              }}
              className="rounded-lg p-2 hover:bg-slate-100
                disabled:opacity-50"
            >
              <RefreshCw
                size={18}
                className={isFetching ? "animate-spin" : ""}
              />
            </button>
          </div>

          <div className="mt-6 space-y-5 text-sm">

            <div className="flex justify-between gap-2">
              <span className="text-slate-500">FastAPI</span>
              <span className={`font-semibold ${
                connected ? "text-emerald-600" : "text-amber-600"
              }`}>
                {isPending
                  ? "Checking"
                  : connected ? "Online" : "Offline"}
              </span>
            </div>

            <div className="flex justify-between gap-2">
              <span className="text-slate-500">Version</span>
              <span>{data?.version ?? "-"}</span>
            </div>

            <div className="flex justify-between gap-2">
              <span className="text-slate-500">Environment</span>
              <span>{data?.environment ?? "-"}</span>
            </div>

            <DatabaseStatus />

            {["Redis", "MLflow"].map((service) => (
              <div
                key={service}
                className="flex justify-between gap-2"
              >
                <span className="text-slate-500">{service}</span>
                <span className="text-slate-400">Planned</span>
              </div>
            ))}

            {isError && (
              <p className="rounded-lg bg-red-50 p-3
                text-xs text-red-600">
                Unable to connect. Verify the FastAPI server
                is running on port 8000.
              </p>
            )}

          </div>
        </article>
      </section>

      <footer className="text-center text-xs text-slate-400">
        DataMind AI · Business Intelligence Workspace
      </footer>
    </div>
  );
}

