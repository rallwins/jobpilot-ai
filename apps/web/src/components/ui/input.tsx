import { InputHTMLAttributes } from "react";

export function Input({
  className = "",
  ...props
}: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={`w-full rounded-lg border border-border bg-white px-3 py-2 text-sm outline-none ring-brand/30 focus:ring-2 ${className}`}
      {...props}
    />
  );
}
