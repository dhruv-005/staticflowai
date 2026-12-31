import React from "react";

type ButtonVariant = "primary" | "secondary" | "danger" | "ghost";

type ButtonSize = "sm" | "md" | "lg";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  asChild?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(({
  className,
  variant = "primary",
  size = "md",
  children,
  ...props
}) => {
  const variants = {
    primary: "bg-[#E53935] text-white hover:bg-[#B91C1C] active:bg-[#B91C1C]",
    secondary: "bg-[#181818] text-[#F5F5F5] hover:bg-[#222222] active:bg-[#222222]",
    danger: "bg-[#EF4442] text-white hover:bg-[#EF4442] active:bg-[#EF4442]",
    ghost: "bg-transparent text-[#E53935] hover:bg-[#F5F5F5] hover:text-[#181818] active:bg-[#F5F5F5] active:text-[#181818]",
  };

  const sizes = {
    sm: "h-8 px-3 text-sm rounded",
    md: "h-10 px-4 text-base rounded",
    lg: "h-12 px-6 text-lg rounded",
  };

  return (
    <button
      className={[
        "inline-flex items-center justify-center",
        "rounded-md",
        "font-medium",
        sizes[size],
        variants[variant],
        "transition-colors",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#E53935]",
        "disabled:opacity-50 disabled:cursor-not-allowed",
      ].join(" "),
      ...props
    }>
      {children}
    </button>
  );
});

Button.displayName = "Button";
