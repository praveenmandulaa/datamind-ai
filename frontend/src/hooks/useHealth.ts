import { useQuery } from "@tanstack/react-query";
import { getHealth } from "../services/healthService";

export function useHealth() {
  return useQuery({
    queryKey: ["application-health"],
    queryFn: getHealth,
    refetchInterval: 15000,
    retry: 1,
  });
}
