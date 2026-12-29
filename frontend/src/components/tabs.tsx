"use client";

import { useState, type ReactNode } from "react";

type Tab = { id: string; label: string; content: ReactNode };

export default function Tabs({ tabs }: { tabs: Tab[] }) {
  const [activeId, setActiveId] = useState(tabs[0].id);

  return (
    <>
      <div role="tablist" className="flex border-b border-foreground/15">
        {tabs.map(({ id, label }) => (
          <button
            key={id}
            type="button"
            role="tab"
            id={`${id}-tab`}
            aria-selected={id === activeId}
            aria-controls={`${id}-panel`}
            onClick={() => setActiveId(id)}
            className={`-mb-px border-b-2 px-4 py-2 text-sm font-medium ${
              id === activeId
                ? "border-indigo-500"
                : "border-transparent text-foreground/60 hover:text-foreground"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Panels stay mounted so switching tabs keeps what was typed. */}
      {tabs.map(({ id, content }) => (
        <div
          key={id}
          role="tabpanel"
          id={`${id}-panel`}
          aria-labelledby={`${id}-tab`}
          hidden={id !== activeId}
          className="pt-6"
        >
          {content}
        </div>
      ))}
    </>
  );
}
