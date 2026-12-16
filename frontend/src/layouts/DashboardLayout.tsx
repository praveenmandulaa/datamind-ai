import { useState, type ReactNode } from "react";
import { Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  BrainCircuit,
  LayoutDashboard,
  Database,
  ChartNoAxesCombined,
  Brain,
  TrendingUp,
  Bot,
  Layers,
  Settings,
  Menu,
  X,
} from "lucide-react";

import UserMenu from "../components/UserMenu";

const navigation = [
  { name: "Overview", icon: LayoutDashboard },
  { name: "Datasets", icon: Database },
  { name: "Data Analytics", icon: ChartNoAxesCombined },
  { name: "Model Training", icon: Brain },
  { name: "Forecasting", icon: TrendingUp },
  { name: "AI Assistant", icon: Bot },
  { name: "Model Registry", icon: Layers },
  { name: "Settings", icon: Settings },
];

interface Props {
  children?: ReactNode;
}

export default function DashboardLayout({ children }: Props) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const navigate = useNavigate();
  const location = useLocation();

  const isOverview = location.pathname === "/";

  const pageTitle = location.pathname === "/admin/users"
    ? "User Administration"
    : "Overview";

  return (
    <div className="min-h-screen bg-slate-50">

      {mobileOpen && (
        <button
          aria-label="Close navigation"
          className="fixed inset-0 z-30 bg-slate-900/40 lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64
          flex-col border-r border-slate-200 bg-white
          transition-transform duration-200
          ${mobileOpen ? "translate-x-0" : "-translate-x-full"}
          lg:translate-x-0`}
      >
        <div className="flex items-center gap-3 border-b
          border-slate-100 p-6">

          <div className="rounded-xl bg-emerald-600 p-2.5 text-white">
            <BrainCircuit size={26} />
          </div>

          <div>
            <h1 className="text-lg font-bold">DataMind AI</h1>

            <p className="text-xs text-slate-500">
              Intelligence Platform
            </p>
          </div>

          <button
            aria-label="Close menu"
            className="ml-auto lg:hidden"
            onClick={() => setMobileOpen(false)}
          >
            <X size={18} />
          </button>
        </div>

        <nav className="flex-1 space-y-1 p-4">

          <p className="mb-4 px-3 text-xs font-semibold
            tracking-wider text-slate-400">
            WORKSPACE
          </p>

          {navigation.map((item, index) => {
            const Icon = item.icon;
            const isActive = index === 0 && isOverview;

            return (
              <button
                key={item.name}
                disabled={index !== 0}
                onClick={() => {
                  if (index === 0) {
                    navigate("/");
                  }

                  setMobileOpen(false);
                }}
                aria-current={isActive ? "page" : undefined}
                className={`flex w-full items-center gap-3
                  rounded-lg px-3 py-3 text-left text-sm
                  font-medium transition-colors
                  ${
                    isActive
                      ? "bg-emerald-50 text-emerald-700"
                      : index === 0
                        ? "text-slate-600 hover:bg-slate-50"
                        : "cursor-not-allowed text-slate-400"
                  }`}
              >
                <Icon size={19} />

                <span>{item.name}</span>
              </button>
            );
          })}
        </nav>

        <div className="m-4 rounded-xl bg-slate-50 p-4">

          <p className="text-xs font-semibold text-emerald-700">
            DEVELOPMENT BUILD
          </p>

          <p className="mt-1 text-xs text-slate-500">
            Phase 4 - Authentication & RBAC
          </p>

        </div>
      </aside>

      <div className="lg:ml-64">

        <header className="sticky top-0 z-20 flex min-h-18
          items-center justify-between gap-3 border-b
          border-slate-200 bg-white px-5 py-3 lg:px-8">

          <div className="flex items-center gap-3">

            <button
              aria-label="Open menu"
              className="lg:hidden"
              onClick={() => setMobileOpen(true)}
            >
              <Menu size={24} />
            </button>

            <span className="font-semibold text-slate-700">
              Workspace / {pageTitle}
            </span>

          </div>

          <UserMenu />

        </header>

        <main className="p-5 lg:p-8">
          {children ?? <Outlet />}
        </main>

      </div>
    </div>
  );
}