import Image from "next/image";

import { withBasePath } from "./lib/basePath";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-2">
      <Image
        src={withBasePath("/logo.webp")}
        alt="FairBuddy logo"
        width={60}
        height={60}
      />

      <h1 className="text-4xl font-bold">FairBuddy</h1>
      <p className="text-gray-600 dark:text-gray-400">Coming soon…</p>
    </main>
  );
}
