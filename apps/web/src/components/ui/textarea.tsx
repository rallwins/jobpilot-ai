import { TextareaHTMLAttributes } from "react";

export function Textarea({
  className = "",
  ...props
}: TextareaHTMLAttributes<HTMLTextAreaElement>) {
  return (
    <textarea
      className={`w-full rounded-lg border border-border bg-white px-3 py-2 text-sm outline-none ring-brand/30 focus:ring-2 ${className}`}
      {...props}
    />
  );
}
