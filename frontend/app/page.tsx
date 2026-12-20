import Image from "next/image";

// next/image does not prefix basePath for static assets, so add it manually.
const basePath = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-2">
      <Image
        src={`${basePath}/logo.webp`}
        alt="FairBuddy logo"
        width={60}
        height={60}
      />

      <h1 className="text-4xl font-bold">FairBuddy</h1>
      <p className="text-gray-500">Coming soon…</p>
    </main>
  );
}
