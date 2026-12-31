import React from "react";
import { Badge } from "../ui/badge";

type SidebarNavItem = {
  name: string;
  href: string;
  icon?: React.ReactNode;
  badge?: { count: number; variant?: "default" | "critical" | "success" | "warning" };
}

type SidebarProps = {
  navItems: SidebarNavItem[];
  onSelect: (href: string) => void;
  isCollapsed?: boolean;
  userName?: string;
  userRole?: string;
}

export const Sidebar = ({
  navItems,
  onSelect,
  isCollapsed = false,
  userName,
  userRole,
}: SidebarProps) => {
  return (
    <nav className="bg-[#181818] h-screen w-64 border-r border-[#222222] sticky left-0 top-0 bottom-0 z-20 flex flex-col p-4">
      <div className="flex items-center justify-between mb-6">
        <span className="text-lg font-semibold">StaticFlowAI</span>
        <Badge count={0} variant="default" />
      </div>
      
      <nav className="space-y-2">
        {navItems.map((item) => (
          <button
            key={item.href}
            onClick={() => onSelect(item.href)}
            className="flex items-center rounded-md px-3 py-2 text-sm text-[#C0C0C0] hover:bg-[#222222] hover:text-[#F5F5F5] transition-colors"
            style={{ width: "100%" }}
          >
            <span className="w-6">{item.icon}</span>
            <span className="flex-1 ml-2">{item.name}</span>
            {item.badge && (
              <Badge count={item.badge.count} variant={item.variant || "default"} />
            )}
          </button>
        ))}
      </nav>

      {userName && (
        <div className="mt-6 text-sm text-[#71717A]">
          Welcome, {userName}
        </div>
      )}

      {userRole && (
        <div className="mt-2 text-xs text-[#71717A]">
          {userRole}
        </div>
      )}
    </nav>
  );
};

Sidebar.displayName = "Sidebar";
