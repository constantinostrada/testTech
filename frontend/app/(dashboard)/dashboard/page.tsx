import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { InferenceForm } from "@/components/inference/inference-form";
import { Activity, Users, Cpu, Database } from "lucide-react";

const stats = [
  { label: "Active Users",      value: "—", icon: Users,    description: "Connected accounts"      },
  { label: "API Requests",      value: "—", icon: Activity, description: "Last 24 hours"           },
  { label: "Model Inferences",  value: "—", icon: Cpu,      description: "SageMaker predictions"   },
  { label: "DB Records",        value: "—", icon: Database, description: "Total rows across tables" },
];

export default function DashboardPage() {
  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Dashboard</h2>
        <p className="text-muted-foreground">
          Overview of your TechStack application.
        </p>
      </div>

      {/* ── Stat cards ─────────────────────────────────────────────────── */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map(({ label, value, icon: Icon, description }) => (
          <Card key={label}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">{label}</CardTitle>
              <Icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{value}</div>
              <p className="mt-1 text-xs text-muted-foreground">{description}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* ── Inference playground ───────────────────────────────────────── */}
      <Card>
        <CardHeader>
          <CardTitle>Inference Playground</CardTitle>
          <CardDescription>
            Send a test request to your SageMaker endpoint via the FastAPI backend.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <InferenceForm />
        </CardContent>
      </Card>
    </div>
  );
}
