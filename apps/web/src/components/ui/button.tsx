import { ButtonHTMLAttributes } from "react";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger";
};

const styles: Record<NonNullable<Props["variant"]>, string> = {
  primary:
    "bg-brand text-white hover:bg-brand-strong shadow-sm disabled:opacity-60",
  secondary:
    "bg-white text-foreground border border-border hover:bg-brand-soft disabled:opacity-60",
  ghost: "bg-transparent text-muted hover:text-foreground hover:bg-white/70",
  danger: "bg-danger text-white hover:opacity-90 disabled:opacity-60",
};

export function Button({
  variant = "primary",
  className = "",
  ...props
}: Props) {
  return (
    <button
      className={`inline-flex items-center justify-center rounded-lg px-4 py-2 text-sm font-medium transition ${styles[variant]} ${className}`}
      {...props}
    />
  );
}
