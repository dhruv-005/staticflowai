import React from "react";

type StatusIndicatorVariant = "default" | "success" | "warning" | "error" | "pending";

interface StatusIndicatorProps {
  status: string;
  variant?: StatusIndicatorVariant;
  size?: "sm" | "md" | "lg";
}

export const StatusIndicator = ({
  status,
  variant = "default",
  size = "md",
}: StatusIndicatorProps) => {
  const statuses = {
    pending: "pending",
    success: "success",
    error: "error",
    warning: "warning",
    default: "default",
  };

  const variants = {
    default: "text-[#71717A]",
    success: "text-[#22C55E]",
    error: "bg-[#EF4442] text-white",
    warning: "#EAB308 text-[#181818]",
  };

  const sizes = {
    sm: "text-sm",
    md: "text-base",
    lg: "text-lg",
  };

  return (
    <span className={[
      "inline-flex items-center rounded px-2 py-1 text-sm uppercase",
      variants[variant],
    ].join(" ")}>
      {status}
    </span>
  );
};

StatusIndicator.displayName = "StatusIndicator";
