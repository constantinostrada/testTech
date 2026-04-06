"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useToast } from "@/lib/hooks/use-toast";
import { inferenceApi } from "@/lib/api/inference";

const inferenceSchema = z.object({
  inputs: z.string().min(1, "Inputs are required"),
});

type InferenceFormValues = z.infer<typeof inferenceSchema>;

export function InferenceForm() {
  const { toast } = useToast();
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<InferenceFormValues>({ resolver: zodResolver(inferenceSchema) });

  const onSubmit = async (values: InferenceFormValues) => {
    setIsLoading(true);
    setResult(null);
    try {
      let parsed: unknown;
      try {
        parsed = JSON.parse(values.inputs);
      } catch {
        parsed = values.inputs.split("\n").filter(Boolean);
      }

      const response = await inferenceApi.predict({
        inputs: Array.isArray(parsed) ? parsed : [parsed],
      });
      setResult(JSON.stringify(response, null, 2));
    } catch (err) {
      toast({
        variant: "destructive",
        title: "Inference failed",
        description: err instanceof Error ? err.message : "Unknown error",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div className="space-y-1">
          <Label htmlFor="inputs">
            Inputs{" "}
            <span className="text-xs text-muted-foreground">
              (JSON array or newline-separated values)
            </span>
          </Label>
          <Textarea
            id="inputs"
            rows={5}
            placeholder='["input 1", "input 2"]'
            className="font-mono text-sm"
            {...register("inputs")}
          />
          {errors.inputs && (
            <p className="text-xs text-destructive">{errors.inputs.message}</p>
          )}
        </div>

        <Button type="submit" disabled={isLoading}>
          {isLoading ? "Running…" : "Run Inference"}
        </Button>
      </form>

      {result && (
        <div className="space-y-1">
          <Label>Response</Label>
          <pre className="overflow-auto rounded-md border bg-muted p-4 text-sm">{result}</pre>
        </div>
      )}
    </div>
  );
}
