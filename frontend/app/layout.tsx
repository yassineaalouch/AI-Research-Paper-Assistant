import type { Metadata } from "next";
import "./globals.css";
import Providers from "@/components/providers";
import Sidebar from "@/components/sidebar";
import ThemeToggle from "@/components/theme-toggle";

export const metadata: Metadata = {
  title: "AI Research Paper Assistant",
  description: "Interact with scientific papers using RAG.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Providers>
          <div className="min-h-screen bg-zinc-50 p-4 dark:bg-zinc-950">
            <div className="mx-auto flex max-w-7xl flex-col gap-4 lg:flex-row">
              <Sidebar />
              <main className="flex-1">
                <div className="mb-4 flex justify-end">
                  <ThemeToggle />
                </div>
                {children}
              </main>
            </div>
          </div>
        </Providers>
      </body>
    </html>
  );
}

