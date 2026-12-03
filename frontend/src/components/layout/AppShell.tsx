import React, { useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import {
  Award,
  Bot,
  Brain,
  Briefcase,
  Building2,
  ClipboardCheck,
  Code2,
  Compass,
  FileSearch,
  FolderKanban,
  GraduationCap,
  IndianRupee,
  Languages,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  Moon,
  ShieldCheck,
  Sparkles,
  Sun,
  Target,
  UserCircle,
  Users,
  BookOpen,
  X,
  ChevronRight,
} from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { useTheme } from "@/contexts/ThemeContext";
import { useLanguage } from "@/contexts/LanguageContext";
import { cn } from "@/lib/utils";
import { Badge, Button } from "@/components/ui/Common";

export const AppShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const { language, toggleLanguage, t } = useLanguage();
  const location = useLocation();
  const navigate = useNavigate();

  const navItems = [
    { to: "/dashboard", label: t("nav_dashboard"), icon: LayoutDashboard },
    { to: "/profile", label: t("nav_profile"), icon: UserCircle },
    { to: "/assessment", label: t("nav_assessment"), icon: ClipboardCheck },
    { to: "/careers", label: t("nav_explorer"), icon: Compass },
    { to: "/recommendations", label: t("nav_recommendations"), icon: Sparkles },
    { to: "/career-twin", label: t("nav_twin"), icon: Brain },
    { to: "/skill-gap", label: t("nav_skill_gap"), icon: Target },
    { to: "/learning", label: t("nav_learning"), icon: BookOpen },
    { to: "/coding-arena", label: t("nav_coding"), icon: Code2 },
    { to: "/projects", label: t("nav_projects"), icon: FolderKanban },
    { to: "/companies", label: t("nav_companies"), icon: Building2 },
    { to: "/salaries", label: t("nav_salaries"), icon: IndianRupee },
    { to: "/jobs", label: t("nav_jobs"), icon: Briefcase },
    { to: "/resume", label: t("nav_resume"), icon: FileSearch },
    { to: "/interviews", label: t("nav_interviews"), icon: MessageSquare },
    { to: "/higher-studies", label: t("nav_higher_studies"), icon: GraduationCap },
    { to: "/assistant", label: t("nav_assistant"), icon: Bot },
    { to: "/community", label: t("nav_community"), icon: Users },
    { to: "/passport", label: t("nav_passport"), icon: Award },
  ];

  if (user?.role === "admin") {
    navItems.push({ to: "/admin", label: t("nav_admin"), icon: ShieldCheck });
  }

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const segments = location.pathname.split("/").filter(Boolean);

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-navy-950 text-slate-900 dark:text-slate-100">
      {/* Mobile backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-950/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          "fixed lg:sticky top-0 left-0 z-40 h-screen w-68 shrink-0 flex flex-col bg-navy-900 text-slate-100 border-r border-navy-800 transition-transform duration-200",
          sidebarOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        )}
      >
        <div className="h-16 px-5 flex items-center justify-between border-b border-navy-800">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-accent-500 flex items-center justify-center font-bold text-white shadow">
              CP
            </div>
            <div>
              <span className="font-bold text-sm tracking-tight text-white block">CareerPath AI</span>
              <span className="text-[11px] text-accent-400 block">B.Tech Navigator</span>
            </div>
          </Link>
          <button
            className="lg:hidden text-slate-400 hover:text-white"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  cn(
                    "flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors",
                    isActive
                      ? "bg-brand-600 text-white shadow-sm"
                      : "text-slate-300 hover:bg-navy-800 hover:text-white"
                  )
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        {user && (
          <div className="p-4 border-t border-navy-800 bg-navy-950/40">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-9 h-9 rounded-full bg-brand-600/30 border border-brand-500/40 flex items-center justify-center text-sm font-semibold text-accent-400">
                {user.full_name.slice(0, 2).toUpperCase()}
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-white truncate">{user.full_name}</p>
                <p className="text-xs text-slate-400 capitalize">{user.role}</p>
              </div>
            </div>
            <Button
              variant="ghost"
              size="sm"
              onClick={handleLogout}
              className="w-full justify-start text-slate-300 hover:text-white hover:bg-navy-800"
            >
              <LogOut className="w-4 h-4" />
              {t("logout")}
            </Button>
          </div>
        )}
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 h-16 glass-nav px-4 sm:px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button
              className="lg:hidden p-2 rounded-lg text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-800"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-1.5 text-sm text-slate-500 dark:text-slate-400 truncate">
              <Link to="/" className="hover:text-brand-600 font-medium">
                Home
              </Link>
              {segments.map((seg, idx) => (
                <React.Fragment key={seg + idx}>
                  <ChevronRight className="w-4 h-4 shrink-0" />
                  <span className="capitalize font-medium text-slate-800 dark:text-slate-200 truncate">
                    {seg.replace(/-/g, " ")}
                  </span>
                </React.Fragment>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Badge variant="cyan" className="hidden md:inline-flex">
              {language === "te" ? "తెలుగు + EN" : "EN / తెలుగు"}
            </Badge>
            <button
              onClick={toggleLanguage}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-medium hover:bg-slate-100 dark:hover:bg-navy-800"
              title="Switch English / Telugu"
            >
              <Languages className="w-4 h-4 text-brand-600 dark:text-accent-400" />
              <span>{language === "en" ? "తెలుగు" : "English"}</span>
            </button>
            <button
              onClick={toggleTheme}
              className="p-2 rounded-xl border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-navy-800"
              aria-label="Toggle theme"
            >
              {theme === "dark" ? (
                <Sun className="w-4 h-4 text-amber-400" />
              ) : (
                <Moon className="w-4 h-4 text-slate-700" />
              )}
            </button>
            {!user && (
              <Link to="/login">
                <Button size="sm">{t("login")}</Button>
              </Link>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};
