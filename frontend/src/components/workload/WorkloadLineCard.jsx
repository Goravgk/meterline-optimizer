import WorkloadLineForm from "./WorkloadLineForm";

export default function WorkloadLineCard({
  workload,
  index,
  onUpdate,
  onDelete,
  onDuplicate,
}) {
  const handleUpdate = (updates) => {
    onUpdate(workload.id, updates);
  };

  return (
    <article
      aria-labelledby={`workload-title-${workload.id}`}
      className="rounded-xl border border-gray-300 bg-white p-5 shadow-sm"
    >
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2
            id={`workload-title-${workload.id}`}
            className="text-lg font-bold text-gray-900"
          >
            {workload.name || `Workload ${index + 1}`}
          </h2>

          <p className="mt-1 text-sm text-gray-700">
            Configuration #{index + 1}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => onDuplicate(workload.id)}
            aria-label={`Duplicate ${workload.name || `workload ${index + 1}`}`}
            className="rounded-lg border border-blue-700 px-3 py-2 text-sm font-semibold text-blue-800 hover:bg-blue-50 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
          >
            Duplicate
          </button>

          <button
            type="button"
            onClick={() => onDelete(workload.id)}
            aria-label={`Delete ${workload.name || `workload ${index + 1}`}`}
            className="rounded-lg border border-red-700 px-3 py-2 text-sm font-semibold text-red-800 hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-red-700 focus:ring-offset-2"
          >
            Delete
          </button>
        </div>
      </div>

      <WorkloadLineForm
        workload={workload}
        onChange={handleUpdate}
      />
    </article>
  );
}
