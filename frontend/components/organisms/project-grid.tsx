import Link from "next/link";
import { ArrowRight } from "lucide-react";

import {
  Card,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/atoms/card";
import { PROJECTS } from "@/lib/projects";

export function ProjectGrid() {
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {PROJECTS.map((project) => (
        <Link key={project.href} href={project.href} className="group block">
          <Card className="h-full transition-colors hover:bg-muted/50">
            <CardHeader>
              <div className="mb-1 text-3xl">{project.emoji}</div>
              <CardTitle className="flex items-center justify-between gap-2">
                <span>{project.title}</span>
                <ArrowRight className="size-4 shrink-0 -translate-x-1 opacity-0 transition-all group-hover:translate-x-0 group-hover:opacity-100" />
              </CardTitle>
              <CardDescription>{project.description}</CardDescription>
            </CardHeader>
          </Card>
        </Link>
      ))}

      <div className="flex items-center justify-center rounded-xl border border-dashed p-6 text-sm text-muted-foreground">
        更多项目开发中…
      </div>
    </div>
  );
}
