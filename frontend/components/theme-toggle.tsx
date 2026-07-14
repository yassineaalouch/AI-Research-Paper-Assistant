"use client";

import { useEffect, useState } from "react";

export default function ThemeToggle() {
  const [dark, setDark] = useState(false);

  useEffect(() => {
    const root = document.documentElement;
    const initialDark = root.classList.contains("dark");
    setDark(initialDark);
  }, []);

  const toggle = () => {
    const root = document.documentElement;
    root.classList.toggle("dark");
    setDark(root.classList.contains("dark"));
  };

  return (
    <button
      type="button"
      onClick={toggle}
      className="rounded-xl border border-zinc-300 px-3 py-2 text-sm dark:border-zinc-700"
    >
      {dark ? "Light" : "Dark"}
    </button>
  );
}

