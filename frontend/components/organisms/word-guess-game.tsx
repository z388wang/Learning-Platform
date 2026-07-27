"use client";

import * as React from "react";
import Image from "next/image";
import { Heart, Lightbulb, RotateCcw } from "lucide-react";

import { Badge } from "@/components/atoms/badge";
import { Button } from "@/components/atoms/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/atoms/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/atoms/dialog";
import { Input } from "@/components/atoms/input";
import { cn } from "@/lib/utils";
import { LEVELS } from "@/lib/levels";

const WORD_LENGTH = 4;
const MAX_CHANCES = 3;
const MAX_HINTS = 3;
const BASE_PATH = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

type Status = "playing" | "cleared" | "won" | "lost";

const emptyCells = () => Array<string>(WORD_LENGTH).fill("");
const noLocks = () => Array<boolean>(WORD_LENGTH).fill(false);
const noFeedback = () => Array<boolean | null>(WORD_LENGTH).fill(null);

export function WordGuessGame() {
  const [levelIndex, setLevelIndex] = React.useState(0);
  const [cells, setCells] = React.useState<string[]>(emptyCells);
  const [locked, setLocked] = React.useState<boolean[]>(noLocks);
  const [feedback, setFeedback] = React.useState<(boolean | null)[]>(noFeedback);
  const [chances, setChances] = React.useState(MAX_CHANCES);
  const [hints, setHints] = React.useState(MAX_HINTS);
  const [status, setStatus] = React.useState<Status>("playing");
  const composingRef = React.useRef(false);

  const level = LEVELS[levelIndex];
  const answer = React.useMemo(() => Array.from(level.answer), [level.answer]);

  const filled = cells.every((c) => c !== "");
  const noHintTargets = answer.every((a, i) => locked[i] || cells[i] === a);
  const showFeedback = status === "playing" && feedback.some((f) => f !== null);
  const correctCount = feedback.filter((f) => f === true).length;

  function focusCell(index: number) {
    document.getElementById(`cell-${index}`)?.focus();
  }

  function focusFrom(start: number, dir: 1 | -1) {
    for (let i = start; i >= 0 && i < WORD_LENGTH; i += dir) {
      if (!locked[i]) {
        focusCell(i);
        return;
      }
    }
  }

  function setCellValue(index: number, value: string) {
    setCells((prev) => {
      const next = [...prev];
      next[index] = value;
      return next;
    });
  }

  function finalizeCell(index: number, raw: string) {
    const chars = Array.from(raw);
    const ch = chars.length > 0 ? chars[chars.length - 1] : "";
    setCellValue(index, ch);
    setFeedback(noFeedback());
    if (ch) focusFrom(index + 1, 1);
  }

  function handleChange(
    index: number,
    event: React.ChangeEvent<HTMLInputElement>,
  ) {
    if (locked[index] || status !== "playing") return;
    const raw = event.target.value;
    if (composingRef.current) {
      setCellValue(index, raw);
      return;
    }
    finalizeCell(index, raw);
  }

  function handleCompositionEnd(
    index: number,
    event: React.CompositionEvent<HTMLInputElement>,
  ) {
    composingRef.current = false;
    finalizeCell(index, event.currentTarget.value);
  }

  function handleSubmit() {
    if (!filled || status !== "playing") return;
    const result = answer.map((a, i) => cells[i] === a);
    setFeedback(result);

    if (result.every(Boolean)) {
      setStatus(levelIndex < LEVELS.length - 1 ? "cleared" : "won");
      return;
    }

    const remaining = chances - 1;
    setChances(remaining);
    if (remaining <= 0) setStatus("lost");
  }

  function handleKeyDown(
    index: number,
    event: React.KeyboardEvent<HTMLInputElement>,
  ) {
    if (composingRef.current || event.nativeEvent.isComposing) return;
    if (event.key === "Backspace" && cells[index] === "" && index > 0) {
      focusFrom(index - 1, -1);
    } else if (event.key === "Enter") {
      handleSubmit();
    }
  }

  function handleHint() {
    if (hints <= 0 || status !== "playing") return;
    const candidates: number[] = [];
    answer.forEach((a, i) => {
      if (!locked[i] && cells[i] !== a) candidates.push(i);
    });
    if (candidates.length === 0) return;
    const target = candidates[Math.floor(Math.random() * candidates.length)];

    setCells((prev) => {
      const next = [...prev];
      next[target] = answer[target];
      return next;
    });
    setLocked((prev) => {
      const next = [...prev];
      next[target] = true;
      return next;
    });
    setFeedback(noFeedback());
    setHints((n) => n - 1);
  }

  function handleNextLevel() {
    setLevelIndex((n) => n + 1);
    setCells(emptyCells());
    setLocked(noLocks());
    setFeedback(noFeedback());
    setStatus("playing");
    setTimeout(() => focusCell(0), 0);
  }

  function handleRestart() {
    setLevelIndex(0);
    setCells(emptyCells());
    setLocked(noLocks());
    setFeedback(noFeedback());
    setChances(MAX_CHANCES);
    setHints(MAX_HINTS);
    setStatus("playing");
    setTimeout(() => focusCell(0), 0);
  }

  function cellClass(i: number) {
    if (locked[i])
      return "border-amber-400! bg-amber-50 text-amber-700 dark:bg-amber-950/40 dark:text-amber-300";
    if (feedback[i] === true)
      return "border-emerald-500! bg-emerald-50 text-emerald-600 dark:bg-emerald-950/40 dark:text-emerald-300";
    if (feedback[i] === false)
      return "border-red-500! bg-red-50 text-red-600 dark:bg-red-950/40 dark:text-red-300";
    return "";
  }

  return (
    <Card className="w-full max-w-2xl">
      <CardHeader>
        <CardTitle className="text-xl">看图猜成语</CardTitle>
        <CardDescription>
          第 {levelIndex + 1} / {LEVELS.length} 关 · 看图猜一个四字成语
        </CardDescription>
        <div className="mt-1 flex gap-2">
          <Badge variant={chances <= 1 ? "destructive" : "secondary"}>
            <Heart className="text-red-500" /> 机会 {chances}
          </Badge>
          <Badge variant="secondary">
            <Lightbulb className="text-amber-500" /> 提示 {hints}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="flex flex-col gap-5">
        <div className="relative aspect-[4/3] w-full overflow-hidden rounded-lg border bg-muted">
          <Image
            key={level.image}
            src={`${BASE_PATH}${encodeURI(level.image)}`}
            alt="看图猜成语"
            fill
            sizes="(max-width: 640px) 100vw, 400px"
            unoptimized
            priority
            className="object-contain"
          />
        </div>

        <div className="flex justify-center gap-3 sm:gap-4">
          {Array.from({ length: WORD_LENGTH }).map((_, i) => (
            <Input
              key={i}
              id={`cell-${i}`}
              value={cells[i]}
              onChange={(e) => handleChange(i, e)}
              onKeyDown={(e) => handleKeyDown(i, e)}
              onCompositionStart={() => {
                composingRef.current = true;
              }}
              onCompositionEnd={(e) => handleCompositionEnd(i, e)}
              onFocus={(e) => e.currentTarget.select()}
              disabled={locked[i] || status !== "playing"}
              autoComplete="off"
              aria-label={`第 ${i + 1} 个字`}
              className={cn(
                "size-16! rounded-lg p-0! text-center text-4xl! sm:size-20!",
                cellClass(i),
              )}
            />
          ))}
        </div>

        {showFeedback && (
          <p className="text-center text-sm text-muted-foreground">
            {correctCount} / {WORD_LENGTH} 个字正确，继续加油
          </p>
        )}
      </CardContent>

      <CardFooter className="gap-2">
        <Button
          variant="outline"
          className="flex-1"
          onClick={handleHint}
          disabled={hints <= 0 || noHintTargets || status !== "playing"}
        >
          <Lightbulb /> 提示
        </Button>
        <Button
          className="flex-1"
          onClick={handleSubmit}
          disabled={!filled || status !== "playing"}
        >
          提交
        </Button>
        <Button
          variant="ghost"
          size="icon"
          onClick={handleRestart}
          aria-label="重新开始"
        >
          <RotateCcw />
        </Button>
      </CardFooter>

      {status !== "playing" && (
        <Dialog open onOpenChange={() => {}}>
          <DialogContent showCloseButton={false} className="text-center">
            <DialogHeader>
              <DialogTitle className="text-center text-xl">
                {status === "won"
                  ? "🎉 恭喜通关！"
                  : status === "cleared"
                    ? "🎉 答对了！"
                    : "游戏结束"}
              </DialogTitle>
              <DialogDescription className="text-center">
                {status === "won"
                  ? `你答对了全部 ${LEVELS.length} 关，太厉害了！`
                  : status === "cleared"
                    ? `第 ${levelIndex + 1} 关通过，答案是「${level.answer}」。`
                    : `机会用完了。正确答案是「${level.answer}」。`}
              </DialogDescription>
            </DialogHeader>
            <DialogFooter className="sm:justify-center">
              {status === "cleared" ? (
                <>
                  <Button variant="outline" onClick={handleRestart}>
                    重新开始
                  </Button>
                  <Button onClick={handleNextLevel}>下一关</Button>
                </>
              ) : (
                <Button onClick={handleRestart}>再玩一次</Button>
              )}
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}
    </Card>
  );
}
