import React from "react";
import { StatusIndicator } from "../ui/status-indicator";
import { Sidebar } from "./sidebar";
import { Navbar } from "./navbar";

type MainLayoutProps = {
  navItems: any[];
  onSelect: any;
  userName?: string;
  userRole?: string;
  hasUnread?: boolean;
  children: React.ReactNode;
};

export const MainLayout = ({
  navItems,
  onSelect,
  userName,
  userRole,
  hasUnread = false,
  children,
}: MainLayoutProps) => {
  return (
    <div className="min-h-screen bg-background">
      <Sidebar
        navItems={navItems}
        onSelect={onSelect}
        userName={userName}
        userRole={userRole}
      />
      <header className="border-b border-[#222222]">
        <Navbar
          items={[
            { name: "Dashboard", href: "/dashboard" },
            { name: "Projects", href: "/projects" },
            { name: "API Generation", href: "/api-generation" },
            { name: "Settings", href: "/settings" },
          ],
          onSelect,
          userName,
          userRole,
        } />
      </header>
      
      <main className="flex-1 ml-64 px-6 py-6">
        {children}
        <div className="mt-4 text-sm text-[#71717A]">
          <StatusIndicator status="pending" />
        </StatusIndicator>
      </main>
    </div>
  );
};

MainLayout.displayName = "MainLayout";
