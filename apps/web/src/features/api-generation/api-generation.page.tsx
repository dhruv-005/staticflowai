import React, { useState } from "react";
import { useAuth } from "../hooks/auth";
import { Input } from "../../components/ui/input";
import { Button } from "../../components/ui/button";
import { Card } from "../dashboard/dashboard-card";

export const ApiGenerationPage = () => {
  const { user } = useAuth();
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [generation, setGeneration] = useState<any | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      setError("Please enter a requirement");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch("/api/generation/request", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${user?.token}`
        },
        body: JSON.stringify({ prompt })
      });

      if (!response.ok) {
        const data = await response.json();
        setError(data.detail || "Generation failed");
        setLoading(false);
        return;
      }

      const data = await response.json();
      setGeneration(data);
      setError(null);
    } catch (err) {
      setError("Network error. Please try again.");
      setLoading(false);
    }
  };

  return (
    <div className="py-8">
      <div className="max-w-2xl mx-auto bg-[#181818] rounded-lg p-6 md:p-8 shadow-lg">
        <h2 className="text-2xl font-bold mb-4">Generate API from Prompt</h2>
        
        {error && (
          <div className="mb-4 p-2 rounded border-red-500 text-red-400">
            {error}
          </div>
        )}
        
        <form onSubmit={handleGenerate} className="space-y-4">
          <Input
            placeholder="Enter a natural language API requirement"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            required
          />
          <Button type="submit" loading={loading} disabled={!prompt.trim()}>
            {loading ? "Generating..." : "Generate API"}
          </Button>
        </form>

        {generation && (
          <Card title="Generated API" generation={generation} />
        )}
      </div>
    </div>
  );
};
