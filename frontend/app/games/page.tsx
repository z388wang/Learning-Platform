import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

import { WordGuessGame } from "@/components/organisms/word-guess-game";

export const metadata: Metadata = {
  title: "看图猜成语",
};

export default function GamesPage() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-4 p-4">
      <div className="w-full max-w-2xl">
        <Link
          href="/"
          className="inline-flex items-center gap-1 text-sm text-muted-foreground transition-colors hover:text-foreground"
        >
          <ArrowLeft className="size-4" /> 返回项目列表
        </Link>
      </div>
      <WordGuessGame />
    </main>
  );
}
