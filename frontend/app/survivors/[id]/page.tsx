"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { api, Survivor, Notification } from "@/lib/api";
import { formatDate, ageFromDob, systemIcon } from "@/lib/utils";
import { ArrowLeft, Send, CheckCircle2, Clock, AlertTriangle, Pill, FileDown, Baby, CalendarClock } from "lucide-react";

const STATUS_CONFIG = {
  overdue: {
    label: "Overdue",
    icon: <AlertTriangle size={12} />,
    pill: "bg-pink-50 text-brand-pink border-pink-200",
    row: "border-l-2 border-brand-pink",
  },
  upcoming: {
    label: "Upcoming",
    icon: <Clock size={12} />,
    pill: "bg-teal-50 text-brand-teal border-teal-200",
    row: "border-l-2 border-brand-teal",
  },
  current: {
    label: "Current",
    icon: <CheckCircle2 size={12} />,
    pill: "bg-green-50 text-green-600 border-green-200",
    row: "border-l-2 border-green-400",
  },
};

export default function SurvivorDetail() {
  const { id } = useParams<{ id: string }>();
  const [survivor, setSurvivor] = useState<Survivor | null>(null);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [sending, setSending] = useState(false);
  const [notifyResult, setNotifyResult] = useState<{ message: string; error: boolean } | null>(null);

  useEffect(() => {
    const sid = parseInt(id);
    api.survivor(sid).then(setSurvivor).catch(console.error);
    api.notifications(sid).then(setNotifications).catch(console.error);
  }, [id]);

  async function handleNotify() {
    setSending(true);
    setNotifyResult(null);
    try {
      const r = await api.notify(parseInt(id));
      if (r.status === "sent") setNotifyResult({ message: "Reminder sent successfully.", error: false });
      else if (r.status === "skipped") setNotifyResult({ message: "No overdue screenings — nothing to send.", error: false });
      else setNotifyResult({ message: "Error sending notification.", error: true });
      api.notifications(parseInt(id)).then(setNotifications);
    } finally {
      setSending(false);
    }
  }

  if (!survivor) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-slate-400 text-sm">Loading patient data...</div>
      </div>
    );
  }

  const overdueScreenings = survivor.screenings.filter((s) => s.status === "overdue");
  const upcomingScreenings = survivor.screenings.filter((s) => s.status === "upcoming");
  const currentScreenings = survivor.screenings.filter((s) => s.status === "current");

  return (
    <div>
      {/* Back */}
      <Link href="/survivors" className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-brand-blue mb-5 transition-colors font-medium">
        <ArrowLeft size={14} /> Back to Survivors
      </Link>

      {/* Patient header card */}
      <div className="bg-white rounded-2xl shadow-card p-6 mb-5 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-brand-blue to-brand-purple flex items-center justify-center text-white text-lg font-bold">
            {survivor.name.split(" ").map((n) => n[0]).join("").slice(0, 2)}
          </div>
          <div>
            <h1 className="text-lg font-bold text-brand-navy">{survivor.name}</h1>
            <p className="text-sm text-slate-400 mt-0.5">
              Age {ageFromDob(survivor.dob)} &nbsp;·&nbsp; DOB {formatDate(survivor.dob)}
            </p>
            <p className="text-xs text-brand-blue font-medium mt-1 bg-blue-50 inline-block px-2.5 py-0.5 rounded-full">
              {survivor.diagnosis}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <div className="text-right">
            <p className="text-2xl font-bold text-brand-pink">{overdueScreenings.length}</p>
            <p className="text-xs text-slate-400">overdue tests</p>
          </div>
          <div className="w-px h-10 bg-slate-100" />
          <a
            href={api.scpUrl(parseInt(id))}
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-2 bg-white border border-slate-200 text-slate-600 px-4 py-2.5 rounded-xl text-sm font-semibold hover:bg-slate-50 transition-colors shadow-sm"
          >
            <FileDown size={13} />
            Download SCP
          </a>
          <button
            onClick={handleNotify}
            disabled={sending}
            className="flex items-center gap-2 bg-brand-blue text-white px-4 py-2.5 rounded-xl text-sm font-semibold hover:bg-brand-blue/90 disabled:opacity-50 transition-colors shadow-sm"
          >
            <Send size={13} />
            {sending ? "Sending..." : "Notify Guardian"}
          </button>
        </div>
      </div>

      {notifyResult && (
        <div className={`mb-5 rounded-xl px-4 py-3 text-sm font-medium border ${notifyResult.error ? "bg-red-50 border-red-200 text-red-700" : "bg-blue-50 border-brand-blue/20 text-brand-blue"}`}>
          {notifyResult.message}
        </div>
      )}

      {/* Clinical Alerts */}
      {(survivor.fertility_counseling || survivor.age_alerts.length > 0) && (
        <div className="space-y-2.5 mb-5">
          {survivor.fertility_counseling && (
            <div className="flex items-start gap-3 bg-amber-50 border border-amber-200 rounded-xl px-4 py-3">
              <Baby size={15} className="text-amber-600 mt-0.5 shrink-0" />
              <div>
                <p className="text-sm font-semibold text-amber-800">Fertility Counseling Indicated</p>
                <p className="text-xs text-amber-700 mt-0.5 leading-relaxed">
                  Treatment history includes alkylating agents or pelvic/abdominal radiation associated with gonadotoxicity. Referral to a reproductive endocrinologist is recommended per COG LTFU v6.0.
                </p>
              </div>
            </div>
          )}
          {survivor.age_alerts.map((alert, i) => (
            <div key={i} className="flex items-start gap-3 bg-indigo-50 border border-indigo-200 rounded-xl px-4 py-3">
              <CalendarClock size={15} className="text-indigo-600 mt-0.5 shrink-0" />
              <div>
                <p className="text-xs font-semibold text-indigo-500 uppercase tracking-wide mb-0.5">Age-Triggered Alert</p>
                <p className="text-sm font-medium text-indigo-900">{alert}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="grid grid-cols-3 gap-5">
        {/* Left column */}
        <div className="space-y-4">

          {/* Patient info */}
          <div className="bg-white rounded-2xl shadow-card p-5">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-4">Patient Info</h3>
            <dl className="space-y-3">
              <InfoRow label="Guardian" value={survivor.guardian_name || "—"} />
              <InfoRow label="Contact" value={survivor.guardian_email || survivor.survivor_email || "—"} />
            </dl>
          </div>

          {/* Treatment history */}
          <div className="bg-white rounded-2xl shadow-card p-5">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-4 flex items-center gap-2">
              <Pill size={12} /> Treatment History
            </h3>
            <div className="space-y-3">
              {survivor.treatment_history.map((t, i) => (
                <div key={i} className="flex items-start gap-3">
                  <div className="w-1.5 h-1.5 rounded-full bg-brand-blue mt-1.5 shrink-0" />
                  <div>
                    <p className="text-sm font-semibold text-brand-navy">{t.agent}</p>
                    <p className="text-xs text-slate-400 capitalize">
                      {t.type.replace(/_/g, " ")}
                      {t.cumulative_dose_mg_m2 ? ` · ${t.cumulative_dose_mg_m2} mg/m²` : ""}
                      {t.site ? ` · ${t.site}` : ""}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Notification log */}
          <div className="bg-white rounded-2xl shadow-card p-5">
            <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-4">Notification Log</h3>
            {notifications.length === 0 ? (
              <p className="text-xs text-slate-400">No notifications sent yet.</p>
            ) : (
              <div className="space-y-3">
                {notifications.slice(0, 5).map((n) => (
                  <div key={n.id} className="flex items-start gap-2.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-brand-teal mt-1.5 shrink-0" />
                    <div>
                      <p className="text-xs font-medium text-slate-700">{n.message_body}</p>
                      <p className="text-[10px] text-slate-400 mt-0.5">{formatDate(n.sent_at)}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right: surveillance schedule */}
        <div className="col-span-2 space-y-4">
          {overdueScreenings.length > 0 && (
            <ScreeningSection title="Overdue" screenings={overdueScreenings} status="overdue" />
          )}
          {upcomingScreenings.length > 0 && (
            <ScreeningSection title="Upcoming" screenings={upcomingScreenings} status="upcoming" />
          )}
          {currentScreenings.length > 0 && (
            <ScreeningSection title="Current" screenings={currentScreenings} status="current" />
          )}
          {survivor.screenings.length === 0 && (
            <div className="bg-white rounded-2xl shadow-card p-10 text-center">
              <p className="text-slate-400 text-sm">No surveillance schedule generated yet.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between items-center text-sm">
      <dt className="text-slate-400 text-xs">{label}</dt>
      <dd className="text-brand-navy font-semibold text-xs text-right max-w-[60%] truncate">{value}</dd>
    </div>
  );
}

function ScreeningSection({
  title,
  screenings,
  status,
}: {
  title: string;
  screenings: object[];
  status: keyof typeof STATUS_CONFIG;
}) {
  const cfg = STATUS_CONFIG[status];
  return (
    <div className="bg-white rounded-2xl shadow-card overflow-hidden">
      <div className="px-5 py-3.5 border-b border-slate-100 flex items-center gap-2.5">
        <span className={`flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full border ${cfg.pill}`}>
          {cfg.icon} {title}
        </span>
        <span className="text-xs text-slate-400">{screenings.length} test{screenings.length !== 1 ? "s" : ""}</span>
      </div>
      <div className="divide-y divide-slate-50">
        {(screenings as ReturnType<typeof Object.values>[number][]).map((sc: ReturnType<typeof Object.values>[number]) => (
          <div key={(sc as {id: number}).id} className={`px-5 py-4 ml-0 ${cfg.row}`}>
            <div className="flex items-start justify-between gap-4">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1.5">
                  <span className="text-base">{systemIcon((sc as {system: string}).system)}</span>
                  <span className="text-sm font-bold text-brand-navy">{(sc as {test_name: string}).test_name}</span>
                  <span className="text-[10px] text-slate-500 bg-slate-100 px-2 py-0.5 rounded-full font-medium">{(sc as {system: string}).system}</span>
                </div>
                <p className="text-xs text-slate-500 leading-relaxed mb-1">{(sc as {rationale: string}).rationale}</p>
                <p className="text-[10px] text-slate-400">{(sc as {guideline_ref: string}).guideline_ref}</p>
              </div>
              <div className="text-right shrink-0">
                <p className="text-[10px] text-slate-400">Every {(sc as {frequency_months: number}).frequency_months}mo</p>
                <p className="text-[10px] text-slate-400 mt-0.5">
                  Last: {(sc as {last_completed: string | null}).last_completed ? formatDate((sc as {last_completed: string}).last_completed) : "Never"}
                </p>
                <p className={`text-xs font-bold mt-1 ${status === "overdue" ? "text-brand-pink" : status === "upcoming" ? "text-brand-teal" : "text-green-600"}`}>
                  Due {formatDate((sc as {due_date: string}).due_date)}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
