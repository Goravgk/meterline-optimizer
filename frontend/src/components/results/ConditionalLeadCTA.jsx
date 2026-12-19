import { useEffect, useId, useState } from "react";
import { submitLeadCapture } from "../../services/savingsService";

const SPEND_BANDS = [
  "Under $1,000 / mo",
  "$1,000 – $5,000 / mo",
  "$5,000 – $25,000 / mo",
  "$25,000+ / mo",
];

const BOOKING_URL =
  import.meta.env.VITE_METERLINE_CALL_URL || "#book-meterline-call";

export default function ConditionalLeadCTA({
  monthlySavings = 0,
  currentMonthlySpend = 0,
}) {
  const formId = useId();
  const headingId = useId();
  const errorId = `${formId}-error`;

  const [email, setEmail] = useState("");
  const [company, setCompany] = useState("");
  const [role, setRole] = useState("");
  const [spendBand, setSpendBand] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState("");
  const [submitted, setSubmitted] = useState(false);

  const tier =
    monthlySavings > 1000
      ? "enterprise_call"
      : monthlySavings >= 50
      ? "standard_report"
      : "price_drop_alert";

  useEffect(() => {
    setSubmitted(false);
    setSubmitError("");
  }, [tier]);

  const handleFormSubmit = async (event) => {
    event.preventDefault();

    const trimmedEmail = email.trim();
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!emailPattern.test(trimmedEmail)) {
      setSubmitError("Please enter a valid email address.");
      return;
    }

    setSubmitting(true);
    setSubmitError("");

    try {
      await submitLeadCapture({
        tier,
        email: trimmedEmail,
        company: company.trim(),
        role: role.trim(),
        spend_band: spendBand,
        monthly_savings: monthlySavings,
        current_monthly_spend: currentMonthlySpend,
      });

      setSubmitted(true);
    } catch (err) {
      setSubmitError(
        err?.message ||
          "Unable to submit your request. Please try again."
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (tier === "enterprise_call") {
    return (
      <section
        aria-labelledby={headingId}
        className="rounded-xl border-2 border-blue-800 bg-blue-950 p-6 text-white shadow-md sm:p-8"
      >
        <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
          <div className="max-w-2xl">
            <p className="text-xs font-bold uppercase tracking-wider text-blue-200">
              High-Impact Savings Opportunity
            </p>

            <h2
              id={headingId}
              className="mt-2 text-2xl font-extrabold tracking-tight text-white sm:text-3xl"
            >
              Book a Meterline Architecture &amp; Implementation Call
            </h2>

            <p className="mt-3 text-base leading-6 text-blue-100">
              You have over $1,000/month in identified AI savings.
              Our team will walk through model routing, prompt
              caching, and batch rollout without regressing
              output quality.
            </p>
          </div>

          <div className="shrink-0">
            <a
              href={BOOKING_URL}
              className="inline-flex w-full items-center justify-center rounded-lg bg-white px-6 py-4 text-base font-extrabold text-blue-950 shadow-sm hover:bg-blue-50 focus:outline-none focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-blue-950 sm:w-auto"
            >
              Schedule Strategy Call →
            </a>
          </div>
        </div>
      </section>
    );
  }
  if (tier === "standard_report") {
    return (
      <section
        aria-labelledby={headingId}
        className="rounded-xl border border-gray-300 bg-white p-6 shadow-sm sm:p-8"
      >
        <h2
          id={headingId}
          className="text-xl font-bold text-gray-950 sm:text-2xl"
        >
          Get Your Full Optimisation Report
        </h2>

        <p className="mt-2 max-w-2xl text-sm leading-6 text-gray-700">
          Receive a shareable breakdown of model recommendations,
          caching settings, and migration steps directly in your inbox.
        </p>

        {submitted ? (
          <div
            role="status"
            className="mt-5 rounded-lg border border-emerald-800 bg-emerald-50 p-4 text-sm font-semibold text-emerald-950"
          >
            Report request received! Check{" "}
            <span className="underline">{email}</span> for your
            Meterline savings breakdown.
          </div>
        ) : (
          <form
            onSubmit={handleFormSubmit}
            noValidate
            className="mt-5 space-y-4"
          >
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <label
                  htmlFor={`${formId}-email`}
                  className="mb-1.5 block text-sm font-semibold text-gray-900"
                >
                  Work Email <span className="text-red-800">*</span>
                </label>

                <input
                  id={`${formId}-email`}
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com"
                  aria-invalid={Boolean(submitError)}
                  aria-describedby={submitError ? errorId : undefined}
                  className="w-full rounded-lg border border-gray-500 bg-white px-3.5 py-2.5 text-gray-950 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
                />
              </div>

              <div>
                <label
                  htmlFor={`${formId}-company`}
                  className="mb-1.5 block text-sm font-semibold text-gray-900"
                >
                  Company (Optional)
                </label>

                <input
                  id={`${formId}-company`}
                  type="text"
                  value={company}
                  onChange={(e) => setCompany(e.target.value)}
                  placeholder="Acme AI"
                  className="w-full rounded-lg border border-gray-500 bg-white px-3.5 py-2.5 text-gray-950 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
                />
              </div>

              <div>
                <label
                  htmlFor={`${formId}-role`}
                  className="mb-1.5 block text-sm font-semibold text-gray-900"
                >
                  Role (Optional)
                </label>

                <input
                  id={`${formId}-role`}
                  type="text"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  placeholder="Engineering Lead"
                  className="w-full rounded-lg border border-gray-500 bg-white px-3.5 py-2.5 text-gray-950 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
                />
              </div>

              <div>
                <label
                  htmlFor={`${formId}-spend-band`}
                  className="mb-1.5 block text-sm font-semibold text-gray-900"
                >
                  Monthly AI Spend Band (Optional)
                </label>

                <select
                  id={`${formId}-spend-band`}
                  value={spendBand}
                  onChange={(e) => setSpendBand(e.target.value)}
                  className="w-full rounded-lg border border-gray-500 bg-white px-3.5 py-2.5 text-gray-950 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
                >
                  <option value="">Select spend range</option>

                  {SPEND_BANDS.map((band) => (
                    <option key={band} value={band}>
                      {band}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {submitError && (
              <p
                id={errorId}
                role="alert"
                className="text-sm font-semibold text-red-800"
              >
                {submitError}
              </p>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-lg bg-blue-700 px-6 py-3 text-sm font-bold text-white hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-gray-500 sm:w-auto"
            >
              {submitting
                ? "Sending Report..."
                : "Email Me the Full Report"}
            </button>
          </form>
        )}
      </section>
    );
  }

  return (
    <section
      aria-labelledby={headingId}
      className="rounded-xl border border-gray-300 bg-white p-6 shadow-sm sm:p-8"
    >
      <h2
        id={headingId}
        className="text-xl font-bold text-gray-950"
      >
        Already optimized — notify me on price drops
      </h2>

      <p className="mt-2 max-w-2xl text-sm leading-6 text-gray-700">
        Your stack is already running efficiently (under $50/month
        in additional savings). Leave your email and we will alert
        you when providers cut token prices or release cheaper
        models in your quality tier.
      </p>

      {submitted ? (
        <div
          role="status"
          className="mt-4 rounded-lg border border-emerald-800 bg-emerald-50 p-4 text-sm font-semibold text-emerald-950"
        >
          You are subscribed! We will notify{" "}
          <span className="underline">{email}</span> when pricing
          drops for your workloads.
        </div>
      ) : (
        <form
          onSubmit={handleFormSubmit}
          noValidate
          className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-end"
        >
          <div className="flex-1">
            <label
              htmlFor={`${formId}-notify-email`}
              className="mb-1.5 block text-sm font-semibold text-gray-900"
            >
              Email Address{" "}
              <span className="text-red-800">*</span>
            </label>

            <input
              id={`${formId}-notify-email`}
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@company.com"
              aria-invalid={Boolean(submitError)}
              aria-describedby={submitError ? errorId : undefined}
              className="w-full rounded-lg border border-gray-500 bg-white px-3.5 py-2.5 text-gray-950 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="rounded-lg bg-blue-700 px-6 py-3 text-sm font-bold text-white hover:bg-blue-800 focus:outline-none focus:ring-2 focus:ring-blue-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-gray-500"
          >
            {submitting
              ? "Subscribing..."
              : "Notify Me on Price Drops"}
          </button>
        </form>
      )}

      {submitError && !submitted && (
        <p
          id={errorId}
          role="alert"
          className="mt-3 text-sm font-semibold text-red-800"
        >
          {submitError}
        </p>
      )}
    </section>
  );
}
