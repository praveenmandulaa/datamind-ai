import {
  Database,
  Columns3,
  AlertCircle,
  ShieldCheck,
} from "lucide-react";

import type { DatasetProfile } from "../../types/dataset";

export default function DatasetProfilePanel({
  profile,
}: {
  profile: DatasetProfile;
}) {

  const cards = [
    {
      label: "Total records",
      value: profile.row_count.toLocaleString(),
      icon: Database,
    },
    {
      label: "Columns",
      value: profile.column_count,
      icon: Columns3,
    },
    {
      label: "Missing values",
      value: profile.missing_cells,
      icon: AlertCircle,
    },
    {
      label: "Completeness",
      value: `${profile.completeness_score}%`,
      icon: ShieldCheck,
    },
  ];

  return (
    <div className="space-y-6">

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {cards.map((card) => {
          const Icon = card.icon;

          return (
            <div
              key={card.label}
              className="rounded-2xl border border-slate-200
                bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500">
                  {card.label}
                </p>

                <Icon className="text-emerald-600" size={21} />
              </div>

              <p className="mt-4 text-3xl font-bold">
                {card.value}
              </p>
            </div>
          );
        })}

      </div>

      <div className="rounded-2xl border bg-white p-6 shadow-sm">

        <h2 className="text-lg font-semibold">
          Column Analysis
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Duplicate records: {profile.duplicate_rows}
        </p>

        <div className="mt-5 overflow-x-auto">

          <table className="w-full text-left text-sm">

            <thead className="bg-slate-50">
              <tr>
                {["Column", "Type", "Unique", "Missing", "Completeness"]
                  .map((label) => (
                    <th key={label} className="px-4 py-3">
                      {label}
                    </th>
                  ))}
              </tr>
            </thead>

            <tbody>
              {profile.columns.map((column) => (
                <tr
                  key={column.name}
                  className="border-b border-slate-100"
                >
                  <td className="px-4 py-4 font-medium">
                    {column.name}
                  </td>

                  <td className="px-4 py-4">
                    <span className="rounded-full bg-emerald-50
                      px-3 py-1 text-xs text-emerald-700">
                      {column.data_type}
                    </span>
                  </td>

                  <td className="px-4 py-4">
                    {column.unique_count}
                  </td>

                  <td className="px-4 py-4">
                    {column.missing_count}
                  </td>

                  <td className="min-w-40 px-4 py-4">

                    <div className="h-2 overflow-hidden
                      rounded-full bg-slate-100">

                      <div
                        className="h-full rounded-full bg-emerald-500"
                        style={{
                          width: `${100 - column.missing_percentage}%`,
                        }}
                      />

                    </div>

                    <p className="mt-1 text-xs text-slate-500">
                      {(100 - column.missing_percentage).toFixed(2)}%
                    </p>

                  </td>
                </tr>
              ))}
            </tbody>

          </table>

        </div>
      </div>

      <div className="rounded-2xl border bg-white p-6 shadow-sm">

        <h2 className="mb-4 text-lg font-semibold">
          Statistical Summary
        </h2>

        <div className="grid gap-4 md:grid-cols-2">

          {profile.columns.map((column) => (
            <div
              key={column.name}
              className="rounded-xl border border-slate-200 p-4"
            >
              <h3 className="mb-3 font-semibold">
                {column.name}
              </h3>

              {Object.entries(column.statistics).map(([key, value]) => (
                <div
                  key={key}
                  className="flex justify-between gap-4
                    border-b border-slate-100 py-2 text-sm"
                >
                  <span className="capitalize text-slate-500">
                    {key.replaceAll("_", " ")}
                  </span>

                  <span className="break-all text-right font-medium">
                    {typeof value === "number"
                      ? value.toLocaleString(undefined, {
                          maximumFractionDigits: 2,
                        })
                      : JSON.stringify(value)}
                  </span>
                </div>
              ))}
            </div>
          ))}

        </div>

      </div>

    </div>
  );
}