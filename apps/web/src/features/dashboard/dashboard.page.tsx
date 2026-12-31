import React, { useEffect, useState } from "react";
import { useAuth } from "../hooks/auth";
import { Button } from "../../components/ui/button";
import { Card } from "./dashboard-card";
import { StatusIndicator } from "../../components/ui/status-indicator";

export const DashboardPage = () => {
  const { user } = useAuth();
  const [projects, setProjects] = useState<any[]>([]);
  const [generations, setGenerations] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadData = async () => {
      if (!user) return;
      
      try {
        const response = await fetch("/api/v1/projects", {
          headers: {
            "Authorization": `Bearer ${user.token}`
          }
        });
        const data = await response.json();
        setProjects(data.projects || []);
      } catch (err) {
        console.error("Failed to load projects:", err);
      }

      const genResponse = await fetch("/api/generation/requests", {
        headers: {
          "Authorization": `Bearer ${user.token}`
        }
      });
      const genData = await genResponse.json();
      setGenerations(genData.generations || []);
      setLoading(false);
    };

    loadData();
  }, [user]);

  if (!user) {
    return <Navigate to="/login" />;
  }

  return (
    <div className="py-8">
      <StatusIndicator status="success" />
      
      <div className="grid md:grid-cols-2 gap-6 mb-6">
        <Card title="Recent Projects">
          {projects.length === 0 && (
            <p className="text-[#71717A] text-sm">
              No projects yet. <a href="/projects" className="underline text-[#E53935]">Create your first project</a>
            </p>
          )}
          {projects.map((project) => (
            <Card key={project.id} project={project} />
          )}
        </Card>

        <Card title="Recent Generations">
          {generations.length === 0 && (
            <p className="text-[#71717A] text-sm">
              No generations yet. <a href="/api-generation" className="underline text-[#E53935]">Generate your first API</a>
            </p>
          )}
          {generations.map((generation) => (
            <Card key={generation.id} generation={generation} />
          )}
        </Card>
      </div>

      <div>
        <StatusIndicator status="pending" />
        <p className="mt-2 text-sm text-[#71717A]">System activity loading...</p>
      </div>
    </div>
  );
};
