import { useQuery } from "@tanstack/react-query";
import { getDatabaseHealth } from "../services/databaseService";

export function useDatabaseHealth() {
  return useQuery({
    queryKey: ["database-health"],
    queryFn: getDatabaseHealth,
    refetchInterval: 15000,
    retry: 1,
  });
}
