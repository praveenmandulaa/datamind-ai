import { useDatabaseHealth } from "../hooks/useDatabaseHealth";

export default function DatabaseStatus() {
  const {
    data,
    isPending,
    isError,
  } = useDatabaseHealth();

  const connected =
    !isError && data?.status === "healthy";

  return (
    <>
      <div className="flex justify-between gap-2">
        <span className="text-slate-500">
          PostgreSQL
        </span>

        <span className={`font-semibold ${
          connected
            ? "text-emerald-600"
            : "text-amber-600"
        }`}>
          {isPending
            ? "Checking"
            : connected
              ? "Online"
              : "Offline"}
        </span>
      </div>

      <div className="flex justify-between gap-2">
        <span className="text-slate-500">
          Database latency
        </span>

        <span className="font-medium text-slate-700">
          {connected && data?.latency_ms != null
            ? `${data.latency_ms} ms`
            : "-"}
        </span>
      </div>
    </>
  );
}
