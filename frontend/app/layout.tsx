import type { Metadata } from "next";
import { Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";
import { Users, MessageSquare, LayoutDashboard, Settings, HelpCircle, LogOut } from "lucide-react";
import { NavLink } from "@/components/NavLink";

const jakarta = Plus_Jakarta_Sans({ subsets: ["latin"], variable: "--font-sans" });

export const metadata: Metadata = {
  title: "Vigil — Pediatric Cancer Survivorship",
  description: "Late effects surveillance tracker for survivorship clinic coordinators",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={jakarta.variable}>
      <body className="font-sans antialiased bg-app min-h-screen">
        <div className="flex min-h-screen">

          {/* Sidebar — white, matches reference */}
          <aside className="w-60 bg-white flex flex-col fixed top-0 left-0 h-full z-20 border-r border-slate-100">

            {/* Brand */}
            <div className="px-6 py-5 flex items-center gap-2.5 border-b border-slate-100">
              <div className="w-8 h-8 flex items-center justify-center shrink-0">
                <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
                  <path d="M 0 16 Q 16 -4 32 16" stroke="#818cf8" strokeWidth="2.8" strokeLinecap="round"/>
                  <path d="M 0 16 Q 16 36 32 16" stroke="#818cf8" strokeWidth="2.8" strokeLinecap="round"/>
                  <circle cx="16" cy="16" r="5" fill="#818cf8"/>
                  <circle cx="16" cy="16" r="9.5" fill="none" stroke="#818cf8" strokeWidth="1.2" strokeOpacity="0.4"/>
                </svg>
              </div>
              <div>
                <span className="text-sm font-bold text-brand-navy tracking-tight">Vigil</span>
                <p className="text-[10px] text-slate-400 leading-none mt-0.5">Survivorship Care</p>
              </div>
            </div>

            {/* Nav */}
            <nav className="flex-1 px-4 py-5 overflow-y-auto">
              <p className="text-[10px] font-semibold text-slate-400 uppercase tracking-widest px-3 mb-2">General</p>
              <div className="space-y-0.5 mb-6">
                <NavLink href="/" icon={<LayoutDashboard size={16} />} label="Dashboard" />
                <NavLink href="/survivors" icon={<Users size={16} />} label="Survivors" />
                <NavLink href="/query" icon={<MessageSquare size={16} />} label="Ask Vigil" />
              </div>

              <p className="text-[10px] font-semibold text-slate-400 uppercase tracking-widest px-3 mb-2">Settings</p>
              <div className="space-y-0.5">
                <NavLink href="/settings" icon={<Settings size={16} />} label="Settings" />
                <NavLink href="/support" icon={<HelpCircle size={16} />} label="Support" />
              </div>
            </nav>

            {/* Footer */}
            <div className="px-4 py-4 border-t border-slate-100">
              <div className="flex items-center gap-3 px-3 py-2 rounded-xl hover:bg-slate-50 cursor-pointer transition-colors">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-blue to-brand-purple flex items-center justify-center text-white text-xs font-bold shrink-0">
                  SC
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-semibold text-brand-navy truncate">Sarah Coordinator</p>
                  <p className="text-[10px] text-slate-400 truncate">COG Survivorship Clinic</p>
                </div>
                <LogOut size={13} className="text-slate-300 shrink-0" />
              </div>
            </div>
          </aside>

          {/* Main area */}
          <div className="ml-60 flex-1 flex flex-col min-h-screen">

            {/* Top bar */}
            <header className="bg-white border-b border-slate-100 px-8 py-3.5 flex items-center justify-end sticky top-0 z-10">
              <div className="flex items-center gap-3">
                <span className="text-xs text-slate-400">COG LTFU Guidelines v6.0</span>
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-blue to-brand-purple flex items-center justify-center text-white text-xs font-bold">
                  SC
                </div>
              </div>
            </header>

            <main className="flex-1 p-8">
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}

