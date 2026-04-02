"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Survivor } from "@/lib/api";
import { ageFromDob } from "@/lib/utils";
import { ChevronRight, Search } from "lucide-react";

export default function SurvivorsPage() {
  const [survivors, setSurvivors] = useState<Survivor[]>([]);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<"all" | "overdue" | "upcoming">("all");

  useEffect(() => {
    api.survivors().then(setSurvivors).catch(console.error);
  }, []);

  const filtered = survivors.filter((s) => {
    const matchSearch =
      s.name.toLowerCase().includes(search.toLowerCase()) ||
      s.diagnosis.toLowerCase().includes(search.toLowerCase());
    const matchFilter =
      filter === "all" ||
      (filter === "overdue" && s.overdue_count > 0) ||
      (filter === "upcoming" && s.upcoming_count > 0);
    return matchSearch && matchFilter;
  });

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-xl font-bold text-brand-navy">Survivors</h1>
        <p className="text-slate-400 text-sm mt-0.5">{survivors.length} patients in your cohort</p>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3 mb-5">
        <div className="relative flex-1 max-w-xs">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            placeholder="Search by name or diagnosis..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-2.5 text-sm border border-slate-200 rounded-xl bg-white focus:outline-none focus:ring-2 focus:ring-brand-blue/20 focus:border-brand-blue/40 placeholder-slate-400"
          />
        </div>
        <div className="flex gap-1.5">
          {(["all", "overdue", "upcoming"] as const).map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-4 py-2 text-xs rounded-xl capitalize font-semibold transition-colors ${
                filter === f
                  ? "bg-brand-blue text-white shadow-sm"
                  : "bg-white border border-slate-200 text-slate-500 hover:border-brand-blue/30 hover:text-brand-blue"
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-2xl shadow-card overflow-hidden">
        {/* Header row */}
        <div className="grid grid-cols-[auto_1fr_1.6fr_60px_80px_80px_32px] gap-4 px-6 py-3.5 bg-slate-50/60 border-b border-slate-100 text-[11px] font-semibold text-slate-400 uppercase tracking-widest">
          <span className="w-8">No</span>
          <span>Name</span>
          <span>Diagnosis</span>
          <span>Age</span>
          <span>Overdue</span>
          <span>Upcoming</span>
          <span></span>
        </div>

        {filtered.length === 0 ? (
          <p className="px-6 py-12 text-sm text-slate-400 text-center">No survivors found.</p>
        ) : (
          <div className="divide-y divide-slate-50">
            {filtered.map((s, idx) => (
              <Link
                key={s.id}
                href={`/survivors/${s.id}`}
                className="grid grid-cols-[auto_1fr_1.6fr_60px_80px_80px_32px] gap-4 items-center px-6 py-4 hover:bg-blue-50/40 transition-colors group"
              >
                <span className="w-8 text-xs text-slate-400 font-medium">
                  {String(idx + 1).padStart(2, "0")}
                </span>
                <div className="flex items-center gap-3 min-w-0">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-blue/20 to-brand-purple/20 flex items-center justify-center text-xs font-bold text-brand-blue shrink-0">
                    {s.name.split(" ").map((n) => n[0]).join("").slice(0, 2)}
                  </div>
                  <span className="text-sm font-semibold text-brand-navy truncate">{s.name}</span>
                </div>
                <span className="text-sm text-slate-500 truncate">{s.diagnosis}</span>
                <span className="text-sm text-slate-500">{ageFromDob(s.dob)}</span>
                <span>
                  {s.overdue_count > 0 ? (
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-brand-pink bg-pink-50 border border-pink-100 px-2 py-0.5 rounded-full">
                      <span className="w-1.5 h-1.5 rounded-full bg-brand-pink inline-block"></span>
                      {s.overdue_count}
                    </span>
                  ) : (
                    <span className="text-slate-300 text-xs">—</span>
                  )}
                </span>
                <span>
                  {s.upcoming_count > 0 ? (
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-brand-teal bg-teal-50 border border-teal-100 px-2 py-0.5 rounded-full">
                      <span className="w-1.5 h-1.5 rounded-full bg-brand-teal inline-block"></span>
                      {s.upcoming_count}
                    </span>
                  ) : (
                    <span className="text-slate-300 text-xs">—</span>
                  )}
                </span>
                <ChevronRight size={14} className="text-slate-300 group-hover:text-brand-blue transition-colors" />
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
