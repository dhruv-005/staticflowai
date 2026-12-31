import React from "react";

interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  variant?: "outline" | "filled";
  error?: boolean;
}

export const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(({
  className,
  variant = "outline",
  error = false,
  ...props
}) => {
  const baseClasses = "bg-transparent border-2 border-[#222222] rounded-md px-3 py-2 text-sm transition-colors focus:outline-none focus:border-[#E53935] focus:ring-2 focus:ring-offset-2 focus:ring-[#E53935] disabled:opacity-50 disabled:cursor-not-allowed";
  const variantClasses = {
    outline: "",
    filled: "bg-[#181818] text-[#F5F5F5]",
  };

  return (
    <textarea
      className={[
        baseClasses,
        variantClasses[variant],
        error && "border-red-500 text-red-400",
      ].filter(Boolean).join(" "),
      ...props
    } />
  );
});

Textarea.displayName = "Textarea";
