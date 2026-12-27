import ExperienceForm from "@/components/experience-form";

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-2xl px-4 py-12">
      <h1 className="mb-8 text-3xl font-semibold tracking-tight">Assault</h1>

      <div role="tablist" className="border-b border-foreground/15">
        <button
          type="button"
          role="tab"
          id="experience-tab"
          aria-selected="true"
          aria-controls="experience-panel"
          className="-mb-px border-b-2 border-indigo-500 px-4 py-2 text-sm font-medium"
        >
          Job Experience
        </button>
      </div>

      <div
        role="tabpanel"
        id="experience-panel"
        aria-labelledby="experience-tab"
        className="pt-6"
      >
        <ExperienceForm />
      </div>
    </main>
  );
}
