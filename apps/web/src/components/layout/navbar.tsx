import React from "react";
import { Badge } from "../ui/badge";

type NavbarItem = {
  name: string;
  href: string;
  external?: boolean;
}

type NavbarProps = {
  items: NavbarItem[];
  onSelect: (href: string) => void;
  userName?: string;
  userRole?: string;
  hasUnread?: boolean;
}

export const Navbar = ({
  items,
  onSelect,
  userName,
  userRole,
  hasUnread = false,
}: NavbarProps) => {
  return (
    <header className="bg-[#181818] border-b border-[#222222] sticky top-0 z-10">
      <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <span className="text-lg font-semibold">StaticFlowAI</span>
          
          <nav className="hidden sm:block">
            <div className="flex items-center gap-4">
              {items.map((item) => (
                <a
                  key={item.href}
                  href={item.href}
                  className="text-[#C0C0C0] hover:text-[#F5F5F5] transition-colors"
                  onClick={() => onSelect(item.href)}
                >
                  {item.name}
                </a>
              ))}
            </div>
          </nav>
        </div>

        <div className="flex items-center gap-4">
          {userName && (
            <div className="text-sm text-[#71717A]">
              {userName}
            </div>
          )}
          
          {userRole && (
            <div className="text-xs text-[#71717A]">
              {userRole}
            </div>
          )}
          
          {hasUnread && (
            <Badge count={1} variant="critical" />
          )}
        </div>
      </div>
    </header>
  );
};

Navbar.displayName = "Navbar";
