"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const items = [
  { href: "/", label: "Upload" },
  { href: "/summary", label: "Summary" },
  { href: "/chat", label: "Chat" },
  { href: "/research-ideas", label: "Research Ideas" },
  { href: "/quiz", label: "Quiz" },
  { href: "/keywords", label: "Keywords" },
];

export default function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="w-full rounded-2xl border border-zinc-200 bg-white p-4 shadow-sm dark:border-zinc-800 dark:bg-zinc-900 lg:w-64">
      <div className="mb-4 text-lg font-semibold">AI Paper Assistant</div>
      <nav className="space-y-2">
        {items.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`block rounded-xl px-3 py-2 text-sm transition ${
                active
                  ? "bg-zinc-900 text-zinc-100 dark:bg-zinc-100 dark:text-zinc-900"
                  : "hover:bg-zinc-100 dark:hover:bg-zinc-800"
              }`}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}

