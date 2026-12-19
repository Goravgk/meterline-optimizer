import { useId } from "react";
import WorkloadLineCard from "../workload/WorkloadLineCard";
import InferredBadge from "./InferredBadge";

const FIELD_LABELS = {
  name: "Workload name",
  provider: "AI provider",
  model: "Model",
  requests_per_month: "Monthly requests",
  avg_input_tokens: "Average input tokens",
  avg_output_tokens: "Average output tokens",
  task_type: "Task type",
  quality_req: "Quality requirement",
  cached_prefix_ratio: "Cached prefix ratio",
  batch_eligible_ratio: "Batch eligible ratio",
};

export default function WorkloadReview({
  workloads = [],
  onUpdate,
  onDelete,
  onDuplicate,
  reviewedWorkloadIds = [],
  onReviewChange,
}) {
  const headingId = useId();

  const safeWorkloads = Array.isArray(workloads)
    ? workloads.filter(
        (workload) =>
          workload &&
          typeof workload.id === "string"
      )
    : [];

  const safeReviewedIds = Array.isArray(reviewedWorkloadIds)
    ? reviewedWorkloadIds
    : [];

  const reviewedCount = safeWorkloads.filter((workload) =>
    safeReviewedIds.includes(workload.id)
  ).length;

  const allReviewed =
    safeWorkloads.length > 0 &&
    reviewedCount === safeWorkloads.length;

  const progressPercentage =
    safeWorkloads.length > 0
      ? (reviewedCount / safeWorkloads.length) * 100
      : 0;

  if (safeWorkloads.length === 0) {
    return null;
  }

  const handleUpdate = (id, updates) => {
    if (typeof onUpdate !== "function") return;

    onUpdate(id, updates);

    onReviewChange?.(id, false);
  };

  const handleReviewChange = (id, checked) => {
    onReviewChange?.(id, checked);
  };

  return (
    <section
      aria-labelledby={headingId}
      className="mt-8 space-y-6"
    >
      <div>
        <p className="text-sm font-bold uppercase tracking-wide text-blue-800">
          AI intake results
        </p>

        <h2
          id={headingId}
          className="mt-2 text-2xl font-bold text-gray-950"
        >
          Review your workloads
        </h2>

        <p className="mt-2 text-sm leading-6 text-gray-700">
          AI has converted your description into workload
          configurations. Check the values carefully,
          especially fields marked as inferred.
        </p>
      </div>

      <div className="rounded-lg border border-gray-300 bg-white p-4">
        <div
          className="flex items-center justify-between gap-3"
          aria-live="polite"
          aria-atomic="true"
        >
          <span className="text-sm font-semibold text-gray-900">
            Workloads reviewed
          </span>

          <span className="text-sm font-bold text-gray-900">
            {reviewedCount}/{safeWorkloads.length}
          </span>
        </div>

        <div
          className="mt-3 h-2 overflow-hidden rounded-full bg-gray-200"
          role="progressbar"
          aria-label="Workload review progress"
          aria-valuemin={0}
          aria-valuemax={safeWorkloads.length}
          aria-valuenow={reviewedCount}
        >
          <div
            className="h-full rounded-full bg-blue-700 transition-all"
            style={{
              width: `${progressPercentage}%`,
            }}
          />
        </div>
      </div>

      <div className="space-y-6">
        {safeWorkloads.map((workload, index) => {
          const reviewed = safeReviewedIds.includes(
            workload.id
          );

          const reviewId = `review-${workload.id}`;

          const inferredFields = Array.isArray(
            workload.inferred_fields
          )
            ? workload.inferred_fields
            : [];

          return (
            <div key={workload.id} className="space-y-3">
              <WorkloadLineCard
                workload={workload}
                index={index}
                onUpdate={handleUpdate}
                onDelete={onDelete}
                onDuplicate={onDuplicate}
              />

              {inferredFields.length > 0 && (
                <div className="rounded-lg border border-amber-700 bg-amber-50 p-4">
                  <h3 className="font-bold text-amber-950">
                    AI-estimated fields
                  </h3>

                  <p className="mt-1 text-sm text-amber-950">
                    These values were estimated by AI.
                    Verify them before proceeding.
                  </p>

                  <ul className="mt-3 space-y-2">
                    {inferredFields.map((field) => (
                      <li
                        key={field}
                        className="flex flex-wrap items-center gap-2"
                      >
                        <span className="text-sm font-medium text-gray-900">
                          {FIELD_LABELS[field] || field}
                        </span>

                        <InferredBadge
                          field={field}
                          inferredFields={inferredFields}
                        />
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="rounded-lg border border-gray-300 bg-white p-4">
                <div className="flex items-start gap-3">
                  <input
                    id={reviewId}
                    name={reviewId}
                    type="checkbox"
                    checked={reviewed}
                    onChange={(event) =>
                      handleReviewChange(
                        workload.id,
                        event.target.checked
                      )
                    }
                    className="mt-1 h-5 w-5 shrink-0 accent-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
                  />

                  <label
                    htmlFor={reviewId}
                    className="cursor-pointer text-sm font-semibold leading-6 text-gray-900"
                  >
                    I have reviewed this workload and verified
                    its values, including all AI-estimated fields.
                  </label>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div
        className={`rounded-lg border p-4 text-sm font-semibold ${
          allReviewed
            ? "border-green-700 bg-green-50 text-green-950"
            : "border-amber-700 bg-amber-50 text-amber-950"
        }`}
      >
        {allReviewed
          ? "All workloads have been reviewed. You can proceed to the savings calculation."
          : `Please review all ${safeWorkloads.length} workloads before calculating savings.`}
      </div>
    </section>
  );
}
