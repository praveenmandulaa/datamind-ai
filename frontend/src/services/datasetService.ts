import api from "./api";

import type {
  Dataset,
  DatasetPreview,
  DatasetProfile,
  Workspace,
} from "../types/dataset";

export const datasetService = {

  async workspaces(): Promise<Workspace[]> {
    const { data } = await api.get<Workspace[]>("/workspaces");
    return data;
  },

  async createWorkspace(name: string): Promise<Workspace> {
    const slug = name.toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");

    const { data } = await api.post<Workspace>("/workspaces", {
      name,
      slug: `${slug || "workspace"}-${crypto.randomUUID().slice(0, 8)}`,
      description: "DataMind AI analytics workspace",
    });

    return data;
  },

  async list(workspaceId: string): Promise<Dataset[]> {
    const { data } = await api.get<Dataset[]>("/datasets", {
      params: {
        workspace_id: workspaceId,
      },
    });

    return data;
  },

  async upload(
    workspaceId: string,
    name: string,
    file: File,
    description: string,
  ): Promise<Dataset> {

    const form = new FormData();

    form.append("workspace_id", workspaceId);
    form.append("name", name);
    form.append("file", file);
    form.append("description", description);

    const { data } = await api.post<Dataset>(
      "/datasets",
      form,
      { timeout: 120000 },
    );

    return data;
  },

  async profile(id: string): Promise<DatasetProfile> {
    const { data } = await api.get<DatasetProfile>(
      `/datasets/${id}/profile`,
    );

    return data;
  },

  async preview(
    id: string,
    page = 1,
    pageSize = 20,
  ): Promise<DatasetPreview> {

    const { data } = await api.get<DatasetPreview>(
      `/datasets/${id}/preview`,
      {
        params: {
          page,
          page_size: pageSize,
        },
        timeout: 60000,
      },
    );

    return data;
  },

  async update(
    id: string,
    name: string,
    description: string | null,
  ): Promise<Dataset> {

    const { data } = await api.patch<Dataset>(
      `/datasets/${id}`,
      { name, description },
    );

    return data;
  },

  async archive(id: string): Promise<void> {
    await api.delete(`/datasets/${id}`);
  },
};
