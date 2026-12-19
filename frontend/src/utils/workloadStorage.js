import {
  WORKLOAD_PROVIDERS,
  TASK_TYPES,
  QUALITY_REQUIREMENTS,
} from "./workloadDefaults";

const STORAGE_KEY = "meterline_workloads";

function isValidWorkloadLine(line) {
  if (
    !line ||
    typeof line !== "object" ||
    Array.isArray(line)
  ) {
    return false;
  }

  const requiredFields = [
    "id",
    "name",
    "provider",
    "model",
    "requests_per_month",
    "avg_input_tokens",
    "avg_output_tokens",
    "task_type",
    "quality_req",
    "cached_prefix_ratio",
    "batch_eligible_ratio",
    "inferred_fields",
  ];

  const hasRequiredFields = requiredFields.every(
    (field) => Object.hasOwn(line, field)
  );

  if (!hasRequiredFields) {
    return false;
  }

  return (
    typeof line.id === "string" &&
    line.id.trim().length > 0 &&
    typeof line.name === "string" &&
    typeof line.provider === "string" &&
    WORKLOAD_PROVIDERS.includes(line.provider) &&
    typeof line.model === "string" &&
    typeof line.task_type === "string" &&
    TASK_TYPES.includes(line.task_type) &&
    typeof line.quality_req === "string" &&
    QUALITY_REQUIREMENTS.includes(line.quality_req) &&

    Number.isFinite(line.requests_per_month) &&
    line.requests_per_month >= 0 &&

    Number.isFinite(line.avg_input_tokens) &&
    line.avg_input_tokens >= 0 &&

    Number.isFinite(line.avg_output_tokens) &&
    line.avg_output_tokens >= 0 &&

    Number.isFinite(line.cached_prefix_ratio) &&
    line.cached_prefix_ratio >= 0 &&
    line.cached_prefix_ratio <= 1 &&

    Number.isFinite(line.batch_eligible_ratio) &&
    line.batch_eligible_ratio >= 0 &&
    line.batch_eligible_ratio <= 1 &&

    Array.isArray(line.inferred_fields) &&
    line.inferred_fields.every(
      (field) => typeof field === "string"
    )
  );
}

function hasIncompleteDraft(workloads) {
  const numericFields = [
    "requests_per_month",
    "avg_input_tokens",
    "avg_output_tokens",
    "cached_prefix_ratio",
    "batch_eligible_ratio",
  ];

  return workloads.some((workload) => {
    if (
      !workload ||
      typeof workload !== "object" ||
      Array.isArray(workload)
    ) {
      return true;
    }

    return numericFields.some(
      (field) =>
        workload[field] === null ||
        workload[field] === ""
    );
  });
}

export function getStoredWorkloads() {
  try {
    const storedData = localStorage.getItem(STORAGE_KEY);

    if (!storedData) {
      return [];
    }

    const parsedData = JSON.parse(storedData);

    if (!Array.isArray(parsedData)) {
      console.warn("Invalid workload storage format.");
      return [];
    }

    const validWorkloads = parsedData.filter(
      isValidWorkloadLine
    );

    const seenIds = new Set();

    return validWorkloads.filter((workload) => {
      if (seenIds.has(workload.id)) {
        return false;
      }

      seenIds.add(workload.id);
      return true;
    });
  } catch (error) {
    console.error("Failed to retrieve workloads:", error);
    return [];
  }
}

export function saveWorkloads(workloads) {
  try {
    if (!Array.isArray(workloads)) {
      throw new TypeError(
        "Workloads must be an array."
      );
    }

    if (hasIncompleteDraft(workloads)) {
      return true;
    }

    const validWorkloads = workloads.filter(
      isValidWorkloadLine
    );

    if (validWorkloads.length !== workloads.length) {
      throw new Error(
        "One or more workloads have an invalid structure."
      );
    }

    const ids = workloads.map(
      (workload) => workload.id
    );

    if (new Set(ids).size !== ids.length) {
      throw new Error(
        "Duplicate workload IDs are not allowed."
      );
    }

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(validWorkloads)
    );

    return true;
  } catch (error) {
    console.error("Failed to save workloads:", error);
    return false;
  }
}

export function clearStoredWorkloads() {
  try {
    localStorage.removeItem(STORAGE_KEY);
    return true;
  } catch (error) {
    console.error("Failed to clear workloads:", error);
    return false;
  }
}

export function hasStoredWorkloads() {
  try {
    return localStorage.getItem(STORAGE_KEY) !== null;
  } catch (error) {
    console.error("Failed to check workload storage:", error);
    return false;
  }
}
