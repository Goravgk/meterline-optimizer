import { useState } from "react";
import { useAIIntake } from "../../hooks/useAIIntake";
import { createWorkloadLine } from "../../utils/workloadDefaults";
import IntakeTextarea from "./IntakeTextarea";
import FallbackBanner from "./FallbackBanner";
import WorkloadReview from "./WorkloadReview";

export default function IntakePanel({
  workloads = [],
  setWorkloads,
  addWorkload,
  updateWorkload,
  deleteWorkload,
  duplicateWorkload,
  clearWorkloads,
  storageError = false,
  onContinue,
}) {
  const {
    loading,
    error,
    fallback,
    parseDescription,
  } = useAIIntake();

  const [reviewedWorkloadIds, setReviewedWorkloadIds] =
    useState([]);

  const normalizeWorkloads = (lines) => {
    if (!Array.isArray(lines)) {
      return [];
    }

    return lines
      .filter(
        (line) =>
          line !== null &&
          typeof line === "object" &&
          !Array.isArray(line)
      )
      .map((line) => {
        const {
          id: _ignoredId,
          inferred_fields,
          ...lineWithoutId
        } = line;

        const cleanEntries = Object.fromEntries(
          Object.entries(lineWithoutId).filter(
            ([, value]) =>
              value !== null && value !== undefined
          )
        );

        return createWorkloadLine({
          ...cleanEntries,
          inferred_fields: Array.isArray(inferred_fields)
            ? inferred_fields
            : [],
        });
      });
  };

  const handleIntakeSubmit = async (description) => {
    const result = await parseDescription(description);

    if (!result) {
      return;
    }

    const normalizedWorkloads = normalizeWorkloads(
      result.workloads
    );

    setWorkloads(normalizedWorkloads);
    setReviewedWorkloadIds([]);
  };

  const handleUpdate = (id, updates) => {
    updateWorkload(id, updates);

    setReviewedWorkloadIds((previous) =>
      previous.filter((item) => item !== id)
    );
  };

  const handleDelete = (id) => {
    deleteWorkload(id);

    setReviewedWorkloadIds((previous) =>
      previous.filter((item) => item !== id)
    );
  };

  const handleDuplicate = (id) => {
    duplicateWorkload(id);
  };

  const handleReviewChange = (id, reviewed) => {
    setReviewedWorkloadIds((previous) => {
      if (reviewed) {
        return previous.includes(id)
          ? previous
          : [...previous, id];
      }

      return previous.filter((item) => item !== id);
    });
  };

  const allReviewed =
    workloads.length > 0 &&
    workloads.every((workload) =>
      reviewedWorkloadIds.includes(workload.id)
    );

  const handleContinue = () => {
    if (!allReviewed || loading) {
      return;
    }

    onContinue?.(workloads);
  };

  const handleClearAll = () => {
    if (workloads.length === 0 || loading) {
      return;
    }

    const confirmed = window.confirm(
      "Are you sure you want to delete all workloads?"
    );

    if (confirmed) {
      clearWorkloads();
      setReviewedWorkloadIds([]);
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-5xl space-y-8">

        <header>
          <p className="text-sm font-bold uppercase tracking-wide text-blue-800">
            Meterline
          </p>

          <h1 className="mt-2 text-3xl font-bold text-gray-950 sm:text-4xl">
            AI Workload Analysis
          </h1>

          <p className="mt-2 max-w-2xl text-base leading-6 text-gray-700">
            Describe your AI usage in plain English.
            We'll generate workload configurations for you
            to review before calculating savings.
          </p>
        </header>

        {storageError && (
          <div
            role="alert"
            className="rounded-lg border border-red-700 bg-red-50 p-4 text-sm font-medium text-red-900"
          >
            Your workloads could not be saved to this browser.
            Your current changes may be lost after refreshing.
          </div>
        )}

        <IntakeTextarea
          onSubmit={handleIntakeSubmit}
          loading={loading}
          error={error}
        />

        <FallbackBanner fallback={fallback} />

        {(fallback || workloads.length === 0) && (
          <section
            aria-label="Manual workload creation"
            className="rounded-xl border border-gray-300 bg-white p-5"
          >
            <h2 className="text-lg font-bold text-gray-950">
              Add workloads manually
            </h2>

            <p className="mt-1 text-sm text-gray-700">
              You can configure your workloads manually
              without using AI.
            </p>

            <button
              type="button"
              onClick={addWorkload}
              disabled={loading}
              className="mt-4 rounded-lg bg-blue-700 px-5 py-3 font-semibold text-white hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-gray-500"
            >
              + Add Workload
            </button>
          </section>
        )}

        {workloads.length > 0 && (
          <WorkloadReview
            workloads={workloads}
            onUpdate={handleUpdate}
            onDelete={handleDelete}
            onDuplicate={handleDuplicate}
            reviewedWorkloadIds={reviewedWorkloadIds}
            onReviewChange={handleReviewChange}
          />
        )}

        {workloads.length > 0 && (
          <section
            aria-label="Workload management actions"
            className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between"
          >
            <p
              className="text-sm font-semibold text-gray-800"
              aria-live="polite"
            >
              {workloads.length}{" "}
              {workloads.length === 1
                ? "workload"
                : "workloads"}{" "}
              configured
            </p>

            <div className="flex flex-col gap-3 sm:flex-row">
              <button
                type="button"
                onClick={addWorkload}
                disabled={loading}
                className="rounded-lg border border-blue-700 px-5 py-3 font-semibold text-blue-800 hover:bg-blue-50 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                + Add Workload
              </button>

              <button
                type="button"
                onClick={handleClearAll}
                disabled={loading}
                className="rounded-lg border border-red-700 px-5 py-3 font-semibold text-red-800 hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-red-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
              >
                Clear All Workloads
              </button>
            </div>
          </section>
        )}

        {workloads.length > 0 && (
          <section
            aria-label="Continue to savings calculation"
            className="rounded-xl border border-gray-300 bg-white p-5"
          >
            <h2 className="text-lg font-bold text-gray-950">
              Ready to calculate?
            </h2>

            <p className="mt-1 text-sm text-gray-700">
              Verify every workload before proceeding
              to the savings calculation.
            </p>

            <button
              type="button"
              onClick={handleContinue}
              disabled={!allReviewed || loading}
              className="mt-4 w-full rounded-lg bg-blue-700 px-5 py-3 font-bold text-white hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-gray-500 sm:w-auto"
            >
              Calculate Savings
            </button>

            {!allReviewed && (
              <p className="mt-3 text-sm font-medium text-amber-900">
                Review every workload before calculating savings.
              </p>
            )}
          </section>
        )}

      </div>
    </main>
  );
}
