"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export function NavLink({ href, icon, label }: { href: string; icon: React.ReactNode; label: string }) {
  const pathname = usePathname();
  const active = href === "/" ? pathname === "/" : pathname.startsWith(href);

  return (
    <Link
      href={href}
      className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm transition-colors group relative font-medium ${
        active
          ? "bg-blue-50 text-brand-blue"
          : "text-slate-500 hover:bg-blue-50 hover:text-brand-blue"
      }`}
    >
      <span className={`transition-colors ${active ? "text-brand-blue" : "group-hover:text-brand-blue"}`}>
        {icon}
      </span>
      <span>{label}</span>
    </Link>
  );
}
