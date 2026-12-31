import React from "react";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  variant?: "outline" | "filled" | "underlined";
  error?: boolean;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(({
  className,
  variant = "outline",
  error = false,
  ...props
}) => {
  const baseClasses = "bg-transparent border-2 border-[#222222] rounded-md px-3 py-2.5 text-sm transition-colors focus:outline-none focus:border-[#E53935] focus:ring-2 focus:ring-offset-2 focus:ring-[#E53935] disabled:opacity-50 disabled:cursor-not-allowed";
  const variantClasses = {
    outline: "",
    filled: "bg-[#181818] text-[#F5F5F5]",
    underlined: "border-0 py-1 rounded-none border-b-2 border-[#222222]",
  };

  return (
    <input
      className={[
        baseClasses,
        variantClasses[variant],
        error && "border-red-500 text-red-400",
      ].filter(Boolean).join(" "),
      ...props
    } />
  );
});

Input.displayName = "Input";
