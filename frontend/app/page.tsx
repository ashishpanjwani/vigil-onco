"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Survivor, Stats } from "@/lib/api";
import { ageFromDob } from "@/lib/utils";
import { Users, AlertTriangle, Clock, Bell, ChevronRight, Send } from "lucide-react";

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [overdue, setOverdue] = useState<Survivor[]>([]);
  const [sending, setSending] = useState(false);
  const [bulkResult, setBulkResult] = useState<{ message: string; error: boolean } | null>(null);

  useEffect(() => {
    api.stats().then(setStats).catch(console.error);
    api.overdue().then((r) => setOverdue(r.survivors.slice(0, 8))).catch(console.error);
  }, []);

  async function handleBulkNotify() {
    setSending(true);
    setBulkResult(null);
    try {
      const r = await api.notifyBulk();
      setBulkResult({ message: `Sent ${r.sent} of ${r.total_processed} reminders.`, error: false });
    } catch {
      setBulkResult({ message: "Error sending notifications.", error: true });
    } finally {
      setSending(false);
    }
  }

  return (
    <div>
      {/* Page header */}
      <div className="flex items-start justify-between mb-7">
        <div>
          <h1 className="text-xl font-bold text-brand-navy">Dashboard</h1>
          <p className="text-slate-400 text-sm mt-0.5">
            {new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })}
          </p>
        </div>
        <button
          onClick={handleBulkNotify}
          disabled={sending}
          className="flex items-center gap-2 bg-brand-blue text-white px-4 py-2.5 rounded-xl text-sm font-semibold hover:bg-brand-blue/90 disabled:opacity-50 transition-colors shadow-sm"
        >
          <Send size={13} />
          {sending ? "Sending..." : "Notify All Overdue"}
        </button>
      </div>

      {bulkResult && (
        <div className={`mb-6 rounded-xl px-4 py-3 text-sm font-medium border ${bulkResult.error ? "bg-red-50 border-red-200 text-red-700" : "bg-blue-50 border-brand-blue/20 text-brand-blue"}`}>
          {bulkResult.message}
        </div>
      )}

      {/* Stat cards — 4 colored tiles */}
      <div className="grid grid-cols-4 gap-5 mb-7">
        <StatCard
          icon={<Users size={20} className="text-white" />}
          iconBg="bg-gradient-to-br from-brand-blue to-blue-400"
          label="Total Survivors"
          value={stats?.total_survivors ?? "—"}
        />
        <StatCard
          icon={<AlertTriangle size={20} className="text-white" />}
          iconBg="bg-gradient-to-br from-brand-pink to-rose-400"
          label="Overdue Screenings"
          value={stats?.overdue_survivors ?? "—"}
          valueColor="text-brand-pink"
        />
        <StatCard
          icon={<Clock size={20} className="text-white" />}
          iconBg="bg-gradient-to-br from-brand-teal to-emerald-400"
          label="Upcoming (90 days)"
          value={stats?.upcoming_tests ?? "—"}
          valueColor="text-brand-teal"
        />
        <StatCard
          icon={<Bell size={20} className="text-white" />}
          iconBg="bg-gradient-to-br from-brand-purple to-violet-400"
          label="Notifications Sent"
          value={stats?.notifications_sent ?? "—"}
          valueColor="text-brand-purple"
        />
      </div>

      {/* Overdue survivors table */}
      <div className="bg-white rounded-2xl shadow-card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <div>
            <h2 className="font-bold text-brand-navy text-sm">Overdue Survivors</h2>
            <p className="text-xs text-slate-400 mt-0.5">Patients requiring immediate follow-up</p>
          </div>
          <Link
            href="/survivors"
            className="text-xs font-semibold text-brand-blue hover:text-brand-blue/80 flex items-center gap-1 bg-blue-50 px-3 py-1.5 rounded-lg transition-colors"
          >
            View all <ChevronRight size={12} />
          </Link>
        </div>

        {/* Table header */}
        <div className="grid grid-cols-[auto_1fr_1.5fr_80px_100px_32px] gap-4 items-center px-6 py-3 bg-slate-50/60 border-b border-slate-100 text-[11px] font-semibold text-slate-400 uppercase tracking-widest">
          <span className="w-8">No</span>
          <span>Name</span>
          <span>Diagnosis</span>
          <span>Age</span>
          <span>Overdue</span>
          <span></span>
        </div>

        {overdue.length === 0 ? (
          <p className="px-6 py-10 text-sm text-slate-400 text-center">Loading...</p>
        ) : (
          <div className="divide-y divide-slate-50">
            {overdue.map((s, idx) => (
              <Link
                key={s.id}
                href={`/survivors/${s.id}`}
                className="grid grid-cols-[auto_1fr_1.5fr_80px_100px_32px] gap-4 items-center px-6 py-4 hover:bg-blue-50/40 transition-colors group"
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
                  <span className="inline-flex items-center gap-1 text-xs font-semibold text-brand-pink bg-pink-50 border border-pink-100 px-2.5 py-1 rounded-full">
                    <span className="w-1.5 h-1.5 rounded-full bg-brand-pink inline-block"></span>
                    {s.overdue_count} overdue
                  </span>
                </span>
                <ChevronRight size={14} className="text-slate-300 group-hover:text-brand-blue transition-colors" />
              </Link>
            ))}
          </div>
        )}
      </div>

      {/* Ask Vigil tip */}
      <div className="mt-5 bg-gradient-to-r from-brand-blue to-brand-purple rounded-2xl px-6 py-5 flex items-center justify-between">
        <div>
          <p className="text-sm font-bold text-white mb-0.5">Ask Vigil AI</p>
          <p className="text-sm text-blue-100">
            &ldquo;Which patients need cardiac screening this quarter?&rdquo;
          </p>
        </div>
        <Link
          href="/query"
          className="shrink-0 bg-white text-brand-blue text-sm font-semibold px-4 py-2 rounded-xl hover:bg-blue-50 transition-colors"
        >
          Open Chat
        </Link>
      </div>
    </div>
  );
}

function StatCard({
  icon,
  iconBg,
  label,
  value,
  valueColor = "text-brand-navy",
}: {
  icon: React.ReactNode;
  iconBg: string;
  label: string;
  value: number | string;
  valueColor?: string;
}) {
  return (
    <div className="bg-white rounded-2xl shadow-card px-5 py-5 flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl ${iconBg} flex items-center justify-center shrink-0`}>
        {icon}
      </div>
      <div>
        <p className="text-xs text-slate-400 font-medium mb-1">{label}</p>
        <p className={`text-2xl font-bold ${valueColor}`}>{value}</p>
      </div>
    </div>
  );
}
