import ExperienceForm from "@/components/experience-form";
import SearchForm from "@/components/search-form";
import Tabs from "@/components/tabs";

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-2xl px-4 py-12">
      <h1 className="mb-8 text-3xl font-semibold tracking-tight">Assault</h1>

      <Tabs
        tabs={[
          {
            id: "experience",
            label: "Job Experience",
            content: <ExperienceForm />,
          },
          { id: "search", label: "Search", content: <SearchForm /> },
        ]}
      />
    </main>
  );
}
