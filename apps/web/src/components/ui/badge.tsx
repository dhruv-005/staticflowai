import React from "react";

type BadgeVariant = "default" | "critical" | "success" | "warning";

type BadgeSize = "sm" | "md" | "lg";

interface BadgeProps extends ReactHTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  size?: BadgeSize;
}

export const Badge = React.forwardRef<HTMLSpanElement, BadgeProps>(({
  className,
  variant = "default",
  size = "md",
  children,
  ...props
}) => {
  const variants = {
    default: "text-[#71717A]",
    critical: "bg-[#EF4442] text-white",
    success: "bg-[#22C55E] text-white",
    warning: "#EAB308 text-[#181818]",
  };

  const sizes = {
    sm: "text-sm px-2 py-0.5 rounded",
    md: "text-base px-3 py-1 rounded",
    lg: "text-lg px-4 py-2 rounded",
  };

  return (
    <span className={[
      "inline-flex items-center rounded",
      sizes[size],
      variants[variant],
      "transition-colors",
    ].join(" ")},
      {...props}
    >
      {children}
    </span>
  );
});

Badge.displayName = "Badge";
