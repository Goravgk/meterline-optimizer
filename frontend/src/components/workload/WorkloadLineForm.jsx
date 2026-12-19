import { useId } from "react";

import {
  WORKLOAD_PROVIDERS,
  TASK_TYPES,
  QUALITY_REQUIREMENTS,
} from "../../utils/workloadDefaults";

import InferredBadge from "../intake/InferredBadge";

export default function WorkloadLineForm({
  workload,
  onChange,
}) {
  const formId = useId();

  const inferredFields = Array.isArray(workload.inferred_fields)
    ? workload.inferred_fields
    : [];

  const updateField = (field, value) => {
    onChange({
      [field]: value,
    });
  };

  const inputClass =
    "w-full rounded-lg border border-gray-500 bg-white px-3 py-2.5 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-600 focus:ring-offset-2";

  const labelClass =
    "text-sm font-semibold text-gray-800";

  const errorClass =
    "mt-1 text-sm font-medium text-red-800";

  const renderFieldLabel = (field, label, id) => (
    <div className="mb-1.5 flex flex-wrap items-center gap-2">
      <label htmlFor={id} className={labelClass}>
        {label}
      </label>

      <InferredBadge
        field={field}
        inferredFields={inferredFields}
      />
    </div>
  );

  const renderTextField = (
    field,
    label,
    placeholder = ""
  ) => {
    const id = `${formId}-${field}`;

    return (
      <div>
        {renderFieldLabel(field, label, id)}

        <input
          id={id}
          name={field}
          type="text"
          value={workload[field] ?? ""}
          placeholder={placeholder}
          onChange={(event) =>
            updateField(field, event.target.value)
          }
          className={inputClass}
        />
      </div>
    );
  };

  const renderNumberField = (
    field,
    label,
    min = 0,
    max,
    step = 1
  ) => {
    const id = `${formId}-${field}`;
    const errorId = `${id}-error`;

    const value = workload[field] ?? "";

    const isInvalid =
      value !== "" &&
      (
        !Number.isFinite(value) ||
        value < min ||
        (max !== undefined && value > max)
      );

    const handleNumberChange = (event) => {
      const rawValue = event.target.value;

      if (rawValue === "") {
        updateField(field, null);
        return;
      }

      const numericValue = Number(rawValue);

      if (
        !Number.isFinite(numericValue) ||
        numericValue < min ||
        (max !== undefined && numericValue > max)
      ) {
        return;
      }

      updateField(field, numericValue);
    };

    const handleNumberBlur = () => {
      if (workload[field] === null || workload[field] === "") {
        updateField(field, min);
      }
    };

    return (
      <div>
        {renderFieldLabel(field, label, id)}

        <input
          id={id}
          name={field}
          type="number"
          min={min}
          max={max}
          step={step}
          value={value}
          onChange={handleNumberChange}
          onBlur={handleNumberBlur}
          aria-invalid={isInvalid}
          aria-describedby={isInvalid ? errorId : undefined}
          className={`${inputClass} ${
            isInvalid ? "border-red-700" : ""
          }`}
        />

        {isInvalid && (
          <p
            id={errorId}
            className={errorClass}
            role="alert"
          >
            {max !== undefined
              ? `Enter a value between ${min} and ${max}.`
              : `Enter a value greater than or equal to ${min}.`}
          </p>
        )}
      </div>
    );
  };

  const renderSelectField = (
    field,
    label,
    options
  ) => {
    const id = `${formId}-${field}`;

    return (
      <div>
        {renderFieldLabel(field, label, id)}

        <select
          id={id}
          name={field}
          value={workload[field] ?? ""}
          onChange={(event) =>
            updateField(field, event.target.value)
          }
          className={inputClass}
        >
          {options.map((option) => (
            <option key={option} value={option}>
              {option.replaceAll("_", " ")}
            </option>
          ))}
        </select>
      </div>
    );
  };

  return (
    <section
      aria-label={`Workload configuration: ${
        workload.name || "New workload"
      }`}
      className="space-y-6"
    >
      <div>
        <h3 className="mb-3 text-base font-bold text-gray-900">
          Basic Information
        </h3>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          {renderTextField(
            "name",
            "Workload Name",
            "e.g. Support Bot"
          )}

          {renderTextField(
            "model",
            "Current Model",
            "e.g. gpt-4o"
          )}

          {renderSelectField(
            "provider",
            "AI Provider",
            WORKLOAD_PROVIDERS
          )}

          {renderSelectField(
            "task_type",
            "Task Type",
            TASK_TYPES
          )}

          {renderSelectField(
            "quality_req",
            "Quality Requirement",
            QUALITY_REQUIREMENTS
          )}
        </div>
      </div>

      <div>
        <h3 className="mb-3 text-base font-bold text-gray-900">
          Usage Information
        </h3>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          {renderNumberField(
            "requests_per_month",
            "Requests Per Month"
          )}

          {renderNumberField(
            "avg_input_tokens",
            "Average Input Tokens"
          )}

          {renderNumberField(
            "avg_output_tokens",
            "Average Output Tokens"
          )}
        </div>
      </div>

      <div>
        <h3 className="mb-3 text-base font-bold text-gray-900">
          Optimization Settings
        </h3>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          {renderNumberField(
            "cached_prefix_ratio",
            "Cached Prefix Ratio",
            0,
            1,
            0.01
          )}

          {renderNumberField(
            "batch_eligible_ratio",
            "Batch Eligible Ratio",
            0,
            1,
            0.01
          )}
        </div>

        <p className="mt-2 text-sm text-gray-700">
          Ratios must be between 0 and 1.
          For example, 0.6 represents 60%.
        </p>
      </div>
    </section>
  );
}
