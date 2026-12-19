
import { useId, useState } from "react";

const EXAMPLE_DESCRIPTION =
  "We run a customer support bot using GPT-4o. " +
  "It handles around 40,000 requests per month, " +
  "with approximately 1,200 input tokens and 300 output tokens per request. " +
  "We need good enough quality. Around 60% of our prompts use cached prefixes.";

export default function IntakeTextarea({
  onSubmit,
  loading = false,
  error = "",
}) {
  const [description, setDescription] = useState("");

  const textareaId = useId();
  const errorId = useId();
  const helpId = useId();

  const handleSubmit = (event) => {
    event.preventDefault();

    const trimmedDescription = description.trim();

    if (
      !trimmedDescription ||
      loading ||
      typeof onSubmit !== "function"
    ) {
      return;
    }

    onSubmit(trimmedDescription);
  };

  const loadExample = () => {
    setDescription(EXAMPLE_DESCRIPTION);
  };

  return (
    <section
      aria-labelledby={`${textareaId}-heading`}
      className="rounded-xl border border-gray-300 bg-white p-5 shadow-sm sm:p-6"
    >
      <div className="mb-5">
        <span className="text-sm font-bold uppercase tracking-wide text-blue-800">
          AI-powered intake
        </span>

        <h2
          id={`${textareaId}-heading`}
          className="mt-2 text-xl font-bold text-gray-950 sm:text-2xl"
        >
          Describe your AI workloads
        </h2>

        <p className="mt-2 text-sm leading-6 text-gray-700">
          Tell us which AI models you use, how much traffic
          you handle, and what quality you need. We'll turn
          your description into workload configurations.
        </p>
      </div>

      <form
        onSubmit={handleSubmit}
        aria-busy={loading}
        className="space-y-4"
      >
        <div>
          <label
            htmlFor={textareaId}
            className="mb-2 block text-sm font-semibold text-gray-900"
          >
            Your workload description
          </label>

          <textarea
            id={textareaId}
            name="description"
            rows={6}
            maxLength={5000}
            required
            value={description}
            onChange={(event) =>
              setDescription(event.target.value)
            }
            placeholder="Example: We use GPT-4o for customer support. We handle 40,000 requests monthly..."
            aria-describedby={`${helpId}${error ? ` ${errorId}` : ""}`}
            aria-invalid={Boolean(error)}
            disabled={loading}
            className="w-full resize-y rounded-lg border border-gray-400 bg-white px-4 py-3 text-gray-950 placeholder:text-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-gray-100"
          />

          <div
            id={helpId}
            className="mt-2 flex flex-wrap justify-between gap-2 text-sm text-gray-700"
          >
            <span>
              Include provider, model, traffic and token usage if known.
            </span>

            <span aria-live="polite">
              {description.length}/5000
            </span>
          </div>
        </div>

        <button
          type="button"
          onClick={loadExample}
          disabled={loading}
          className="text-sm font-semibold text-blue-800 underline underline-offset-4 hover:text-blue-950 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:opacity-50"
        >
          Try an example
        </button>

        {error && (
          <div
            id={errorId}
            role="alert"
            className="rounded-lg border border-red-700 bg-red-50 p-3 text-sm font-medium text-red-900"
          >
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={
            loading ||
            !description.trim() ||
            typeof onSubmit !== "function"
          }
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-700 px-5 py-3 font-semibold text-white transition-colors hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-gray-500 sm:w-auto"
        >
          {loading ? (
            <>
              <span
                aria-hidden="true"
                className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent"
              />
              <span aria-live="polite">
                Analyzing workloads...
              </span>
            </>
          ) : (
            "Analyze My Workloads"
          )}
        </button>
      </form>
    </section>
  );
}
