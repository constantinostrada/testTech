import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { ArrowRight, Layers, Zap, Database, Cloud } from "lucide-react";

const features = [
  {
    icon: Layers,
    title: "Next.js + shadcn/ui",
    description:
      "Server components, App Router, and a beautiful accessible component library.",
  },
  {
    icon: Zap,
    title: "FastAPI Backend",
    description:
      "High-performance async Python API with automatic OpenAPI documentation.",
  },
  {
    icon: Database,
    title: "PostgreSQL",
    description:
      "Async SQLAlchemy ORM with Alembic migrations for reliable data persistence.",
  },
  {
    icon: Cloud,
    title: "AWS SageMaker",
    description:
      "Scalable ML inference pipelines integrated directly into the API layer.",
  },
];

export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col">
      {/* ── Hero ───────────────────────────────────────────────────────── */}
      <section className="flex flex-1 flex-col items-center justify-center gap-6 px-4 py-24 text-center">
        <Badge variant="secondary" className="text-sm">
          Production-Ready Boilerplate
        </Badge>

        <h1 className="max-w-3xl text-5xl font-bold tracking-tight sm:text-6xl">
          Welcome to{" "}
          <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
            TechStack
          </span>
        </h1>

        <p className="max-w-xl text-lg text-muted-foreground">
          A full-stack AI application starter: Next.js frontend, FastAPI backend,
          PostgreSQL database, and AWS SageMaker inference — all wired together and
          ready to ship.
        </p>

        <div className="flex flex-wrap justify-center gap-4">
          <Button asChild size="lg">
            <Link href="/dashboard">
              Go to Dashboard <ArrowRight className="ml-2 h-4 w-4" />
            </Link>
          </Button>
          <Button variant="outline" size="lg" asChild>
            <a
              href="http://localhost:8000/api/v1/docs"
              target="_blank"
              rel="noreferrer"
            >
              API Docs
            </a>
          </Button>
        </div>
      </section>

      {/* ── Feature cards ──────────────────────────────────────────────── */}
      <section className="container mx-auto grid gap-6 px-4 pb-24 sm:grid-cols-2 lg:grid-cols-4">
        {features.map(({ icon: Icon, title, description }) => (
          <Card key={title} className="transition-shadow hover:shadow-md">
            <CardHeader className="pb-2">
              <Icon className="mb-2 h-8 w-8 text-primary" />
              <CardTitle className="text-base">{title}</CardTitle>
            </CardHeader>
            <CardContent>
              <CardDescription>{description}</CardDescription>
            </CardContent>
          </Card>
        ))}
      </section>
    </main>
  );
}
