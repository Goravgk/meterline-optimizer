import { useCallback, useRef, useState } from "react";
import { parseWorkloadDescription } from "../services/intakeService";

export function useAIIntake() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [fallback, setFallback] = useState(false);
  const [hasParsed, setHasParsed] = useState(false);
  const isSubmittingRef = useRef(false);

  const parseDescription = useCallback(async (description) => {
    if (isSubmittingRef.current) {
      return null;
    }

    if (
      typeof description !== "string" ||
      !description.trim()
    ) {
      setError("Please describe your AI workload first.");
      return null;
    }

    isSubmittingRef.current = true;

    setLoading(true);
    setError("");
    setFallback(false);
    setHasParsed(false);

    try {
      const result = await parseWorkloadDescription(
        description.trim()
      );

      if (
        !result ||
        typeof result !== "object" ||
        !Array.isArray(result.workloads)
      ) {
        throw new Error(
          "The server returned an invalid intake response."
        );
      }

      setFallback(Boolean(result.fallback));
      setHasParsed(true);

      return result;
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Unable to process your workload description.";

      setError(message);

      return null;
    } finally {
      isSubmittingRef.current = false;
      setLoading(false);
    }
  }, []);

  const resetIntake = useCallback(() => {
    if (isSubmittingRef.current) {
      return;
    }

    setError("");
    setFallback(false);
    setHasParsed(false);
    setLoading(false);
  }, []);

  return {
    loading,
    error,
    fallback,
    hasParsed,
    parseDescription,
    resetIntake,
  };
}
