import { ProjectGrid } from "@/components/organisms/project-grid";

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-16">
      <header className="mb-8">
        <h1 className="text-3xl font-semibold tracking-tight">我的项目</h1>
        <p className="mt-1 text-muted-foreground">选择一个项目进入</p>
      </header>
      <ProjectGrid />
    </main>
  );
}
