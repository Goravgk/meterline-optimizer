
import { useCallback, useState } from "react";
import { calculateWorkloadSavings } from "../services/savingsService";

export function useSavingsCalculation() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const calculateSavings = useCallback(async (workloads) => {
    if (!Array.isArray(workloads) || workloads.length === 0) {
      setError("Please add at least one workload before calculating savings.");
      setResults(null);
      return null;
    }

    setLoading(true);
    setError("");
    setResults(null);

    try {
      const calculationResults =
        await calculateWorkloadSavings(workloads);

      setResults(calculationResults);

      return calculationResults;
    } catch (err) {
      setError(
        err?.message ||
          "Unable to calculate savings. Please try again."
      );

      setResults(null);

      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const resetResults = useCallback(() => {
    setResults(null);
    setError("");
    setLoading(false);
  }, []);

  return {
    results,
    loading,
    error,
    calculateSavings,
    resetResults,
  };
}
