
export default function InferredBadge({
  field,
  inferredFields = [],
}) {
  const isInferred =
    typeof field === "string" &&
    Array.isArray(inferredFields) &&
    inferredFields.includes(field);

  if (!isInferred) {
    return null;
  }

  return (
    <span
      aria-label={`${field.replaceAll("_", " ")} was inferred by AI. Please verify this value.`}
      className="ml-2 inline-flex items-center gap-1 rounded-full border border-amber-700 bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-950"
      title="This value was estimated by AI. Please verify it."
    >
      <svg
        aria-hidden="true"
        viewBox="0 0 20 20"
        fill="currentColor"
        className="h-3.5 w-3.5"
      >
        <path
          fillRule="evenodd"
          d="M8.485 2.495a1.75 1.75 0 0 1 3.03 0l6.02 10.535A1.75 1.75 0 0 1 16.02 15.65H3.98a1.75 1.75 0 0 1-1.515-2.62L8.485 2.495ZM10 6a.75.75 0 0 0-.75.75v3.5a.75.75 0 0 0 1.5 0v-3.5A.75.75 0 0 0 10 6Zm0 6.5a1 1 0 1 0 0 2 1 1 0 0 0 0-2Z"
          clipRule="evenodd"
        />
      </svg>

      Inferred — verify
    </span>
  );
}
