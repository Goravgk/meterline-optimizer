import { useWorkloads } from "../../hooks/useWorkloads";
import WorkloadLineCard from "./WorkloadLineCard";
import WorkloadActions from "./WorkloadActions";

export default function WorkloadBuilder() {
  const {
    workloads,
    addWorkload,
    updateWorkload,
    deleteWorkload,
    duplicateWorkload,
    clearWorkloads,
    storageError,
  } = useWorkloads();

  const handleClearAll = () => {
    if (workloads.length === 0) return;

    const confirmed = window.confirm(
      "Are you sure you want to delete all workloads?"
    );

    if (confirmed) {
      clearWorkloads();
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-5xl">

        <header className="mb-8">
          <p className="mb-2 text-sm font-bold uppercase tracking-wide text-blue-800">
            Meterline
          </p>

          <h1 className="text-3xl font-bold tracking-tight text-gray-950 sm:text-4xl">
            AI Workload Builder
          </h1>

          <p className="mt-3 max-w-2xl text-base text-gray-700">
            Add your AI workloads to understand your current
            usage and prepare for cost optimization.
          </p>
        </header>

        {storageError && (
          <div
            role="alert"
            className="mb-6 rounded-lg border border-red-700 bg-red-50 p-4 text-sm font-medium text-red-900"
          >
            Your workloads could not be saved to this browser.
            Your current changes may be lost after refreshing.
          </div>
        )}

        <section
          aria-labelledby="workload-section-title"
          className="space-y-5"
        >
          <div>
            <h2
              id="workload-section-title"
              className="text-xl font-bold text-gray-950"
            >
              Your Workloads
            </h2>

            <p className="mt-1 text-sm text-gray-700">
              Configure each AI application separately.
            </p>
          </div>

          {workloads.length === 0 ? (
            <div className="rounded-xl border-2 border-dashed border-gray-400 bg-white px-5 py-12 text-center">
              <h3 className="text-lg font-bold text-gray-900">
                No workloads added yet
              </h3>

              <p className="mt-2 text-sm text-gray-700">
                Start by adding your first AI workload.
              </p>

              <button
                type="button"
                onClick={addWorkload}
                className="mt-5 rounded-lg bg-blue-700 px-5 py-3 font-semibold text-white hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
              >
                + Add Your First Workload
              </button>
            </div>
          ) : (
            <div className="space-y-5">
              {workloads.map((workload, index) => (
                <WorkloadLineCard
                  key={workload.id}
                  workload={workload}
                  index={index}
                  onUpdate={updateWorkload}
                  onDelete={deleteWorkload}
                  onDuplicate={duplicateWorkload}
                />
              ))}
            </div>
          )}
        </section>

        <WorkloadActions
          workloadCount={workloads.length}
          onAdd={addWorkload}
          onClear={handleClearAll}
        />

      </div>
    </main>
  );
}
