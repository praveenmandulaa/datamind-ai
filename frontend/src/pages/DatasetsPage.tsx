import { useEffect, useState } from "react";
import axios from "axios";

import {
  Database,
  UploadCloud,
  FileSpreadsheet,
  Search,
  Eye,
  Trash2,
  Pencil,
  Plus,
  HardDrive,
  Layers,
  ShieldCheck,
  LoaderCircle,
} from "lucide-react";

import { datasetService } from "../services/datasetService";

import DatasetPreviewTable from
  "../components/datasets/DatasetPreviewTable";

import DatasetProfilePanel from
  "../components/datasets/DatasetProfilePanel";

import type {
  Dataset,
  DatasetPreview,
  DatasetProfile,
  Workspace,
} from "../types/dataset";


function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }
  }

  return "Operation failed. Please try again.";
}


export default function DatasetsPage() {

  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [workspaceId, setWorkspaceId] = useState("");

  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [search, setSearch] = useState("");

  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [dragging, setDragging] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [selected, setSelected] = useState<Dataset | null>(null);

  const [preview, setPreview] =
    useState<DatasetPreview | null>(null);

  const [profile, setProfile] =
    useState<DatasetProfile | null>(null);


  useEffect(() => {
  let active = true;

  async function loadDatasets() {
    await Promise.resolve();

    if (!active) return;

    setDatasets([]);
    setSelected(null);
    setPreview(null);
    setProfile(null);

    if (!workspaceId) {
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const items = await datasetService.list(workspaceId);

      if (active) {
        setDatasets(items);
      }

    } catch (err) {
      if (active) {
        setError(errorMessage(err));
      }

    } finally {
      if (active) {
        setLoading(false);
      }
    }
  }

  void loadDatasets();

  return () => {
    active = false;
  };

}, [workspaceId]);


  async function reloadDatasets() {
    if (!workspaceId) return;

    setDatasets(
      await datasetService.list(workspaceId),
    );
  }


  async function createWorkspace() {
    const value = window.prompt("Enter workspace name");

    if (!value?.trim()) return;

    setBusy(true);
    setError("");

    try {
      const workspace =
        await datasetService.createWorkspace(value.trim());

      setWorkspaces((items) => [...items, workspace]);
      setWorkspaceId(workspace.id);

      setMessage("Workspace created successfully.");

    } catch (err) {
      setError(errorMessage(err));

    } finally {
      setBusy(false);
    }
  }


  function chooseFile(value: File | null) {
    setError("");

    if (!value) return;

    if (!/\.(csv|xlsx)$/i.test(value.name)) {
      setError("Only CSV and XLSX files are supported.");
      return;
    }

    if (value.size > 20 * 1024 * 1024) {
      setError("Maximum file size is 20 MB.");
      return;
    }

    setFile(value);
    setName(value.name.replace(/\.[^.]+$/, ""));
  }


  async function uploadDataset() {

    if (!file || !workspaceId || !name.trim()) {
      setError("Select a workspace, file and dataset name.");
      return;
    }

    setBusy(true);
    setError("");
    setMessage("");

    try {
      await datasetService.upload(
        workspaceId,
        name.trim(),
        file,
        description,
      );

      setFile(null);
      setName("");
      setDescription("");

      await reloadDatasets();

      setMessage("Dataset uploaded and profiled successfully.");

    } catch (err) {
      setError(errorMessage(err));

    } finally {
      setBusy(false);
    }
  }


  async function inspectDataset(dataset: Dataset) {
    setBusy(true);
    setError("");

    try {
      const [statistics, records] = await Promise.all([
        datasetService.profile(dataset.id),
        datasetService.preview(dataset.id),
      ]);

      setSelected(dataset);
      setProfile(statistics);
      setPreview(records);

    } catch (err) {
      setError(errorMessage(err));

    } finally {
      setBusy(false);
    }
  }


  async function changePage(page: number) {
    if (!selected) return;

    setBusy(true);

    try {
      setPreview(
        await datasetService.preview(selected.id, page),
      );

    } catch (err) {
      setError(errorMessage(err));

    } finally {
      setBusy(false);
    }
  }


  async function renameDataset(dataset: Dataset) {

    const value = window.prompt(
      "Enter new dataset name",
      dataset.name,
    );

    if (!value?.trim()) return;

    setBusy(true);
    setError("");

    try {
      const updated = await datasetService.update(
        dataset.id,
        value.trim(),
        dataset.description,
      );

      if (selected?.id === updated.id) {
        setSelected(updated);
      }

      await reloadDatasets();

      setMessage("Dataset updated successfully.");

    } catch (err) {
      setError(errorMessage(err));

    } finally {
      setBusy(false);
    }
  }


  async function archiveDataset(dataset: Dataset) {

    if (!window.confirm(
      `Archive "${dataset.name}"?`,
    )) return;

    setBusy(true);
    setError("");

    try {
      await datasetService.archive(dataset.id);

      if (selected?.id === dataset.id) {
        setSelected(null);
        setProfile(null);
        setPreview(null);
      }

      await reloadDatasets();

      setMessage("Dataset archived successfully.");

    } catch (err) {
      setError(errorMessage(err));

    } finally {
      setBusy(false);
    }
  }


  const filtered = datasets.filter((dataset) =>
    dataset.name.toLowerCase().includes(search.toLowerCase()),
  );

  const totalRows = datasets.reduce(
    (sum, dataset) => sum + (dataset.version?.row_count || 0),
    0,
  );

  const totalBytes = datasets.reduce(
    (sum, dataset) => sum + (dataset.version?.file_size_bytes || 0),
    0,
  );

  const totalCells = datasets.reduce(
    (sum, dataset) => sum +
      (dataset.version?.profile.total_cells || 0),
    0,
  );

  const missingCells = datasets.reduce(
    (sum, dataset) => sum +
      (dataset.version?.profile.missing_cells || 0),
    0,
  );

const completeness = totalCells
  ? `${(100 * (1 - missingCells / totalCells)).toFixed(2)}%`
  : "N/A";

  const cards = [
    {
      label: "Total datasets",
      value: datasets.length,
      icon: Database,
    },
    {
      label: "Total records",
      value: totalRows.toLocaleString(),
      icon: Layers,
    },
    {
      label: "Completeness",
      value: completeness,
      icon: ShieldCheck,
    },
    {
      label: "Active dataset storage",
      value: `${(totalBytes / 1024 / 1024).toFixed(2)} MB`,
      icon: HardDrive,
    },
  ];


  return (
    <div className="space-y-6">

      <section className="rounded-2xl bg-gradient-to-r
        from-emerald-900 to-emerald-600 p-8 text-white">

        <p className="text-sm font-semibold text-emerald-100">
          DATAMIND AI / DATA WORKSPACE
        </p>

        <h1 className="mt-3 text-3xl font-bold">
          Dataset Management
        </h1>

        <p className="mt-3 max-w-2xl text-emerald-50">
          Upload, explore and profile your business data
          before analytics and machine learning.
        </p>

      </section>


      <div className="flex flex-wrap items-center gap-3">

        <select
          value={workspaceId}
          disabled={busy || loading}
          onChange={(event) => setWorkspaceId(event.target.value)}
          className="rounded-xl border border-slate-200
            bg-white px-4 py-3 text-sm"
        >
          <option value="">Select workspace</option>

          {workspaces.map((workspace) => (
            <option key={workspace.id} value={workspace.id}>
              {workspace.name}
            </option>
          ))}
        </select>

        <button
          disabled={busy || loading}
          onClick={createWorkspace}
          className="flex items-center gap-2 rounded-xl
            border bg-white px-4 py-3 text-sm font-medium
            text-emerald-700"
        >
          <Plus size={18} />
          New Workspace
        </button>

      </div>


      {error && (
        <div role="alert" className="rounded-xl border
          border-red-200 bg-red-50 p-4 text-red-700">
          {error}
        </div>
      )}

      {message && (
        <div role="status" className="rounded-xl border
          border-emerald-200 bg-emerald-50 p-4 text-emerald-700">
          {message}
        </div>
      )}


      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

        {cards.map((card) => {
          const Icon = card.icon;

          return (
            <div
              key={card.label}
              className="rounded-2xl border border-slate-200
                bg-white p-6 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500">
                  {card.label}
                </span>

                <div className="rounded-xl bg-emerald-50
                  p-3 text-emerald-600">
                  <Icon size={22} />
                </div>
              </div>

              <p className="mt-4 text-3xl font-bold">
                {card.value}
              </p>
            </div>
          );
        })}

      </div>


      <section className="rounded-2xl border bg-white p-6 shadow-sm">

        <h2 className="text-lg font-semibold">
          Upload Dataset
        </h2>

        <div
          onDragOver={(event) => {
            event.preventDefault();
            if (!busy) setDragging(true);
          }}

          onDragLeave={() => setDragging(false)}

          onDrop={(event) => {
            event.preventDefault();
            setDragging(false);

            if (!busy) {
              chooseFile(event.dataTransfer.files[0] || null);
            }
          }}

          className={`mt-5 rounded-2xl border-2 border-dashed
            p-10 text-center transition-colors
            ${dragging
              ? "border-emerald-600 bg-emerald-100"
              : "border-emerald-200 bg-emerald-50/40"}`}
        >

          <UploadCloud
            size={42}
            className="mx-auto text-emerald-600"
          />

          <p className="mt-4 font-semibold">
            {file ? file.name : "Drag and drop your dataset"}
          </p>

          <p className="mt-2 text-sm text-slate-500">
            CSV or XLSX files up to 20 MB
          </p>

          <label className="mt-4 inline-block cursor-pointer
            rounded-lg border bg-white px-5 py-2 text-sm">

            Browse Files

            <input
              type="file"
              accept=".csv,.xlsx"
              disabled={busy}
              className="sr-only"
              onChange={(event) => {
                chooseFile(event.target.files?.[0] || null);
                event.target.value = "";
              }}
            />

          </label>

        </div>


        <div className="mt-5 grid gap-4 md:grid-cols-2">

          <input
            value={name}
            maxLength={200}
            disabled={busy}
            onChange={(event) => setName(event.target.value)}
            placeholder="Dataset name"
            className="rounded-xl border px-4 py-3 text-sm"
          />

          <input
            value={description}
            maxLength={2000}
            disabled={busy}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Description (optional)"
            className="rounded-xl border px-4 py-3 text-sm"
          />

        </div>

        <button
          disabled={!file || !workspaceId || busy || loading}
          onClick={uploadDataset}
          className="mt-5 flex items-center gap-2 rounded-xl
            bg-emerald-600 px-6 py-3 font-medium text-white
            hover:bg-emerald-700 disabled:opacity-40"
        >
          {busy
            ? <LoaderCircle className="animate-spin" size={18} />
            : <UploadCloud size={18} />}

          {busy ? "Processing..." : "Upload & Analyze"}
        </button>

      </section>


      <section className="overflow-hidden rounded-2xl
        border bg-white shadow-sm">

        <div className="flex flex-wrap items-center
          justify-between gap-4 p-6">

          <h2 className="text-lg font-semibold">
            Your Datasets
          </h2>

          <div className="flex items-center gap-2
            rounded-xl border px-3 py-2">

            <Search size={18} className="text-slate-400" />

            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search datasets..."
              className="bg-transparent text-sm outline-none"
            />

          </div>
        </div>

        {loading ? (

          <p className="p-10 text-center text-slate-500">
            Loading datasets...
          </p>

        ) : filtered.length === 0 ? (

          <div className="p-12 text-center text-slate-500">

            <Database size={40} className="mx-auto text-slate-300" />

            <p className="mt-4">No datasets found.</p>

          </div>

        ) : (

          <div className="overflow-x-auto">

            <table className="w-full text-left text-sm">

              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  {["Dataset", "Format", "Rows", "Columns",
                    "Status", "Actions"].map((label) => (
                    <th key={label} className="px-5 py-3">
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>

                {filtered.map((dataset) => (
                  <tr
                    key={dataset.id}
                    className="border-t hover:bg-slate-50"
                  >

                    <td className="px-5 py-4">

                      <div className="flex items-center gap-3">

                        <FileSpreadsheet
                          size={25}
                          className="text-emerald-600"
                        />

                        <div>
                          <p className="font-semibold">
                            {dataset.name}
                          </p>

                          <p className="text-xs text-slate-500">
                            {dataset.version?.original_filename}
                          </p>
                        </div>

                      </div>

                    </td>

                    <td className="px-5 py-4">
                      {dataset.version?.file_format || "â€”"}
                    </td>

                    <td className="px-5 py-4">
                      {dataset.version?.row_count.toLocaleString()}
                    </td>

                    <td className="px-5 py-4">
                      {dataset.version?.column_count}
                    </td>

                    <td className="px-5 py-4">

                      <span className="rounded-full bg-emerald-50
                        px-3 py-1 text-xs text-emerald-700">
                        {dataset.status}
                      </span>

                    </td>

                    <td className="px-5 py-4">

                      <div className="flex gap-3">

                        <button
                          title="Inspect dataset"
                          aria-label="Inspect dataset"
                          disabled={busy}
                          onClick={() => inspectDataset(dataset)}
                          className="text-emerald-600"
                        >
                          <Eye size={19} />
                        </button>

                        <button
                          title="Rename dataset"
                          aria-label="Rename dataset"
                          disabled={busy}
                          onClick={() => renameDataset(dataset)}
                          className="text-slate-500"
                        >
                          <Pencil size={19} />
                        </button>

                        <button
                          title="Archive dataset"
                          aria-label="Archive dataset"
                          disabled={busy}
                          onClick={() => archiveDataset(dataset)}
                          className="text-red-500"
                        >
                          <Trash2 size={19} />
                        </button>

                      </div>

                    </td>

                  </tr>
                ))}

              </tbody>

            </table>

          </div>
        )}

      </section>


      {selected && profile && preview && (

        <section className="space-y-5">

          <div className="flex items-center justify-between">

            <div>
              <h2 className="text-2xl font-bold">
                {selected.name}
              </h2>

              <p className="text-sm text-slate-500">
                Dataset analysis and preview
              </p>
            </div>

            <button
              disabled={busy}
              onClick={() => {
                setSelected(null);
                setProfile(null);
                setPreview(null);
              }}
              className="rounded-lg border bg-white px-4 py-2"
            >
              Close
            </button>

          </div>

          <DatasetProfilePanel profile={profile} />

          <DatasetPreviewTable
            preview={preview}
            onPageChange={(page) => {
              if (!busy) void changePage(page);
            }}
          />

        </section>
      )}

    </div>
  );
}
