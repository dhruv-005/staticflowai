import React from "react";

interface DashboardCardProps {
  title: string;
  project?: any;
  generation?: any;
}

export const DashboardCard = ({
  title,
  project,
  generation,
}: DashboardCardProps) => {
  return (
    <div className="bg-[#181818] rounded-lg p-4 border border-[#222222] hover:border-[#3A3A3A] transition-colors">
      <h3 className="text-sm font-semibold text-[#71717A] mb-2">{title}</h3>
      
      {project && (
        <div className="text-sm text-[#C0C0C0]">
          <span>Project:</span> {project.name}
        </div>
      )}
      
      {generation && (
        <div className="mt-2 text-sm text-[#71717A]">
          <span>Status:</span> {generation.status}
        </div>
      )}
    </div>
  );
};

DashboardCard.displayName = "DashboardCard";
