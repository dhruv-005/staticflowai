import React, { useEffect, useState } from "react";
import { useAuth } from "../hooks/auth";
import { Button } from "../../components/ui/button";
import { Card } from "../dashboard/dashboard-card";

export const ProjectsPage = () => {
  const { user } = useAuth();
  const [projects, setProjects] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadProjects = async () => {
      if (!user) return;
      
      try {
        const response = await fetch("/api/v1/projects", {
          headers: {
            "Authorization": `Bearer ${user.token}`
          }
        });
        const data = await response.json();
        setProjects(data.projects || []);
        setLoading(false);
      } catch (err) {
        console.error("Failed to load projects:", err);
        setLoading(false);
      }
    };

    loadProjects();
  }, [user]);

  if (!user) {
    return null;
  }

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-semibold text-[#F5F5F5]">My Projects</h2>
      
      {loading && (
        <p className="text-[#71717A]">Loading projects...</p>
      )}
      
      {!loading && projects.length === 0 && (
        <p className="text-[#71717A]">
          No projects yet. <a href="/projects/create" className="underline text-[#E53935]">Create your first project</a>
        </p>
      )}
      
      {loading || projects.length > 0 && (
        <div className="grid gap-4">
          {projects.map((project) => (
            <Card
              key={project.id}
              title={project.name}
              description={project.description}
            />)
        </div>
      )}
      
      <Button
        href="/projects/create"
        className="mt-4"
      >
        Create New Project
      </Button>
    </div>
  );
};
