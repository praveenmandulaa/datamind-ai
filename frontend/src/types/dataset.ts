export interface ColumnProfile {
  name: string;
  data_type: string;
  missing_count: number;
  missing_percentage: number;
  unique_count: number;
  statistics: Record<string, unknown>;
}

export interface DatasetProfile {
  row_count: number;
  column_count: number;
  total_cells: number;
  missing_cells: number;
  duplicate_rows: number;
  completeness_score: number;
  columns: ColumnProfile[];
}

export interface DatasetPreview {
  columns: string[];
  records: Record<string, unknown>[];
  page: number;
  page_size: number;
  total_records: number;
  total_pages: number;
}

export interface Workspace {
  id: string;
  name: string;
  slug: string;
  owner_id: string;
}

export interface DatasetVersion {
  id: string;
  version_number: number;
  original_filename: string;
  file_format: string;
  file_size_bytes: number;
  row_count: number;
  column_count: number;
  checksum: string | null;
  profile: DatasetProfile;
}

export interface Dataset {
  id: string;
  workspace_id: string;
  created_by: string;
  name: string;
  description: string | null;
  source_type: string;
  status: string;
  created_at: string;
  updated_at: string;
  version: DatasetVersion | null;
}