import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return "—";
  return new Date(dateStr).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function ageFromDob(dob: string): number {
  const birth = new Date(dob);
  const today = new Date();
  let age = today.getFullYear() - birth.getFullYear();
  const m = today.getMonth() - birth.getMonth();
  if (m < 0 || (m === 0 && today.getDate() < birth.getDate())) age--;
  return age;
}

export function statusColor(status: string) {
  switch (status) {
    case "overdue":
      return "destructive" as const;
    case "upcoming":
      return "secondary" as const;
    default:
      return "outline" as const;
  }
}

export function systemIcon(system: string): string {
  const map: Record<string, string> = {
    Cardiac: "❤️",
    Endocrine: "⚗️",
    Neurological: "🧠",
    Pulmonary: "🫁",
    Sensory: "👂",
    Urinary: "🔬",
    Musculoskeletal: "🦴",
    Gastrointestinal: "🫀",
    Reproductive: "🧬",
    General: "📋",
    "Subsequent Neoplasms": "⚠️",
  };
  return map[system] ?? "🔹";
}
