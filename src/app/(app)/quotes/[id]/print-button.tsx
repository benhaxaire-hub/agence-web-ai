"use client";

export function PrintButton() {
  return (
    <button onClick={() => window.print()} className="inline-flex min-h-11 items-center rounded-xl bg-brand px-4 text-sm font-semibold text-white">
      Imprimer / PDF
    </button>
  );
}
