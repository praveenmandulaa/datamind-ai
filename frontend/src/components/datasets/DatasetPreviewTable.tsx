import type { DatasetPreview } from "../../types/dataset";

interface Props {
  preview: DatasetPreview;
  onPageChange: (page: number) => void;
}

export default function DatasetPreviewTable({
  preview,
  onPageChange,
}: Props) {
  return (
    <div className="overflow-hidden rounded-2xl border
      border-slate-200 bg-white shadow-sm">

      <div className="border-b border-slate-100 p-5">
        <h2 className="text-lg font-semibold">
          Dataset Preview
        </h2>

        <p className="text-sm text-slate-500">
          {preview.total_records.toLocaleString()} records
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">

          <thead className="bg-slate-50 text-slate-600">
            <tr>
              {preview.columns.map((column) => (
                <th
                  key={column}
                  className="whitespace-nowrap px-4 py-3"
                >
                  {column}
                </th>
              ))}
            </tr>
          </thead>

          <tbody>
            {preview.records.map((record, index) => (
              <tr
                key={index}
                className="border-t border-slate-100
                  hover:bg-emerald-50/40"
              >
                {preview.columns.map((column) => (
                  <td
                    key={column}
                    className="whitespace-nowrap px-4 py-3"
                  >
                    {record[column] == null ? (
                      <span className="rounded bg-amber-50
                        px-2 py-1 text-xs text-amber-700">
                        Missing
                      </span>
                    ) : (
                      String(record[column])
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>

        </table>
      </div>

      <div className="flex items-center justify-between
        border-t border-slate-100 p-4">

        <span className="text-sm text-slate-500">
          Page {preview.page} of {preview.total_pages}
        </span>

        <div className="flex gap-2">

          <button
            disabled={preview.page <= 1}
            onClick={() => onPageChange(preview.page - 1)}
            className="rounded-lg border px-4 py-2 text-sm
              disabled:opacity-40"
          >
            Previous
          </button>

          <button
            disabled={preview.page >= preview.total_pages}
            onClick={() => onPageChange(preview.page + 1)}
            className="rounded-lg bg-emerald-600 px-4 py-2
              text-sm text-white disabled:opacity-40"
          >
            Next
          </button>

        </div>
      </div>
    </div>
  );
}