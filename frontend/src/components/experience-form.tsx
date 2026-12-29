"use client";

import { useState, type SubmitEvent } from "react";

// Mirrors CompanyExperienceRequest in src/config/schema.py.
type CompanyExperienceRequest = {
  company_payload: {
    name: string;
    position: string;
    start_date: string; // YYYY-MM-DD
    end_date: string | null;
  };
  experience_payload: {
    project_title: string;
    content: string;
    technologies: { name: string }[];
  };
};

type Status = { ok: boolean; message: string } | null;

const inputClass =
  "mt-1 block w-full rounded-md border border-foreground/20 bg-transparent px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30";

export default function ExperienceForm() {
  const [submitting, setSubmitting] = useState(false);
  const [status, setStatus] = useState<Status>(null);
  const [startDate, setStartDate] = useState("");

  async function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const field = (name: string) => String(data.get(name) ?? "").trim();

    const technologies = [
      ...new Set(
        field("technologies")
          .split(",")
          .map((name) => name.trim())
          .filter(Boolean),
      ),
    ].map((name) => ({ name }));

    const payload: CompanyExperienceRequest = {
      company_payload: {
        name: field("company_name"),
        position: field("job_title"),
        start_date: field("start_date"),
        end_date: field("end_date") || null,
      },
      experience_payload: {
        project_title: field("project_title"),
        content: field("experience"),
        technologies,
      },
    };

    setSubmitting(true);
    setStatus(null);

    try {
      const response = await fetch("/api/experiences", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const body = await response.json().catch(() => null);
        const detail = Array.isArray(body?.detail)
          ? body.detail
              .map(
                (e: { loc: (string | number)[]; msg: string }) =>
                  `${e.loc.at(-1)}: ${e.msg}`,
              )
              .join(", ")
          : `Request failed with status ${response.status}`;
        throw new Error(detail);
      }

      const result: { chunks_indexed: number; message: string } =
        await response.json();
      setStatus({
        ok: true,
        message: `${result.message} (${result.chunks_indexed} chunks).`,
      });
      form.reset();
      setStartDate("");
    } catch (error) {
      setStatus({
        ok: false,
        message: error instanceof Error ? error.message : "Something went wrong",
      });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div className="grid gap-5 sm:grid-cols-2">
        <label className="block text-sm font-medium">
          Company name
          <input
            name="company_name"
            required
            pattern=".*\S.*"
            maxLength={255}
            className={inputClass}
          />
        </label>
        <label className="block text-sm font-medium">
          Job title
          <input
            name="job_title"
            required
            pattern=".*\S.*"
            maxLength={255}
            className={inputClass}
          />
        </label>
        <label className="block text-sm font-medium">
          Start date
          <input
            type="date"
            name="start_date"
            required
            onChange={(e) => setStartDate(e.target.value)}
            className={inputClass}
          />
        </label>
        <label className="block text-sm font-medium">
          End date
          <input
            type="date"
            name="end_date"
            min={startDate || undefined}
            className={inputClass}
          />
        </label>
      </div>

      <label className="block text-sm font-medium">
        Project title
        <input
          name="project_title"
          required
          pattern=".*\S.*"
          className={inputClass}
        />
      </label>

      <label className="block text-sm font-medium">
        Technologies
        <input
          name="technologies"
          placeholder="Comma-separated, e.g. Python, FastAPI, PostgreSQL"
          className={inputClass}
        />
      </label>

      <label className="block text-sm font-medium">
        Experience
        <textarea
          name="experience"
          required
          rows={10}
          placeholder="What did you work on, build, or lead?"
          className={inputClass}
        />
      </label>

      <button
        type="submit"
        disabled={submitting}
        className="rounded-md bg-indigo-600 px-5 py-2 text-sm font-medium text-white hover:bg-indigo-500 disabled:opacity-50"
      >
        {submitting ? "Indexing…" : "Index experience"}
      </button>

      {status && (
        <p
          role={status.ok ? "status" : "alert"}
          className={`text-sm ${status.ok ? "text-green-600" : "text-red-600"}`}
        >
          {status.message}
        </p>
      )}
    </form>
  );
}
