import { useCallback, useEffect, useState } from "react";
import { createWorkloadLine } from "../utils/workloadDefaults";

import {
  getStoredWorkloads,
  saveWorkloads,
  clearStoredWorkloads,
} from "../utils/workloadStorage";

export function useWorkloads() {
  const [workloads, setWorkloads] = useState(
    () => getStoredWorkloads()
  );

  const [storageError, setStorageError] = useState(false);

  useEffect(() => {
    const success = saveWorkloads(workloads);
    setStorageError(!success);
  }, [workloads]);

  const addWorkload = useCallback(() => {
    const newWorkload = createWorkloadLine();

    setWorkloads((previous) => [
      ...previous,
      newWorkload,
    ]);

    return newWorkload.id;
  }, []);

  const updateWorkload = useCallback((id, updates) => {
    setWorkloads((previous) =>
      previous.map((workload) =>
        workload.id === id
          ? { ...workload, ...updates, id }
          : workload
      )
    );
  }, []);

  const deleteWorkload = useCallback((id) => {
    setWorkloads((previous) =>
      previous.filter((workload) => workload.id !== id)
    );
  }, []);

  const duplicateWorkload = useCallback((id) => {
    setWorkloads((previous) => {
      const original = previous.find(
        (workload) => workload.id === id
      );

      if (!original) {
        return previous;
      }

      const { id: _ignoredId, ...originalWithoutId } = original;

      const duplicate = createWorkloadLine({
        ...originalWithoutId,
        name: `${original.name} (Copy)`,
        inferred_fields: [
          ...(original.inferred_fields ?? []),
        ],
      });

      return [...previous, duplicate];
    });
  }, []);

  const clearWorkloads = useCallback(() => {
    setWorkloads([]);
    clearStoredWorkloads();
  }, []);

  return {
    workloads,
    setWorkloads,
    addWorkload,
    updateWorkload,
    deleteWorkload,
    duplicateWorkload,
    clearWorkloads,
    storageError,
  };
}
