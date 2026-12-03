import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowLeft, KeyRound, MailCheck, UserPlus, LogIn } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { apiRequest } from "@/services/api";
import type { Branch } from "@/types";
import { Badge, Button, Card } from "@/components/ui/Common";

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const user = await login(email, password);
      showToast("Welcome back!", `Signed in as ${user.full_name}`, "success");
      navigate(user.role === "admin" ? "/admin" : "/dashboard");
    } catch (err) {
      showToast("Sign in failed", err instanceof Error ? err.message : "Invalid credentials", "error");
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemo = (demoEmail: string, demoPass: string) => {
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-slate-50 dark:bg-navy-950">
      <div className="w-full max-w-md space-y-4">
        <Link to="/" className="inline-flex items-center gap-1.5 text-sm text-slate-600 dark:text-slate-400 hover:text-brand-600">
          <ArrowLeft className="w-4 h-4" /> Back to Home
        </Link>
        <Card className="p-6 sm:p-8">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-brand-600 text-white flex items-center justify-center font-bold">
              CP
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-900 dark:text-white">Sign in to CareerPath AI</h1>
              <p className="text-xs text-slate-500">Access your personalized B.Tech roadmap</p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-1">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@college.edu"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm focus:ring-2 focus:ring-brand-500 outline-none"
              />
            </div>
            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="block text-sm font-medium">Password</label>
                <Link to="/forgot-password" className="text-xs text-brand-600 hover:underline">
                  Forgot password?
                </Link>
              </div>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm focus:ring-2 focus:ring-brand-500 outline-none"
              />
            </div>
            <Button type="submit" loading={submitting} className="w-full">
              <LogIn className="w-4 h-4" /> Sign In
            </Button>
          </form>

          <div className="mt-6 pt-5 border-t border-slate-200 dark:border-slate-800">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold text-slate-500 uppercase">Demo Accounts</span>
              <Badge variant="amber">Seeded Demo</Badge>
            </div>
            <div className="grid grid-cols-3 gap-2">
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={() => fillDemo("student@careerpath.demo", "Student@123")}
              >
                Student
              </Button>
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={() => fillDemo("mentor@careerpath.demo", "Mentor@123")}
              >
                Mentor
              </Button>
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={() => fillDemo("admin@careerpath.demo", "Admin@123")}
              >
                Admin
              </Button>
            </div>
          </div>

          <p className="text-center text-sm text-slate-600 dark:text-slate-400 mt-6">
            New here?{" "}
            <Link to="/register" className="text-brand-600 font-semibold hover:underline">
              Create an account
            </Link>
          </p>
        </Card>
      </div>
    </div>
  );
};

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [branches, setBranches] = useState<Branch[]>([]);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [branchCode, setBranchCode] = useState("CSE");
  const [collegeName, setCollegeName] = useState("");
  const [currentYear, setCurrentYear] = useState(2);
  const [graduationYear, setGraduationYear] = useState(2028);
  const [role, setRole] = useState<"student" | "mentor">("student");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    apiRequest<Branch[]>("/api/branches").then(setBranches).catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await register({
        full_name: fullName,
        email,
        password,
        role,
        branch_code: branchCode,
        college_name: collegeName || undefined,
        current_year: currentYear,
        graduation_year: graduationYear,
      });
      showToast(
        "Account Created",
        res.email_verification_demo_token
          ? `Demo verification token: ${res.email_verification_demo_token.slice(0, 12)}...`
          : "Welcome to CareerPath AI!",
        "success"
      );
      navigate("/dashboard");
    } catch (err) {
      showToast("Registration failed", err instanceof Error ? err.message : "Could not register", "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-slate-50 dark:bg-navy-950">
      <div className="w-full max-w-lg space-y-4">
        <Link to="/" className="inline-flex items-center gap-1.5 text-sm text-slate-600 dark:text-slate-400 hover:text-brand-600">
          <ArrowLeft className="w-4 h-4" /> Back to Home
        </Link>
        <Card className="p-6 sm:p-8">
          <h1 className="text-xl font-bold text-slate-900 dark:text-white mb-1">Create Your CareerPath AI Account</h1>
          <p className="text-xs text-slate-500 mb-6">Tailored for B.Tech students across all engineering branches</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-1">Full Name</label>
                <input
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Ananya Verma"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Account Role</label>
                <select
                  value={role}
                  onChange={(e) => setRole(e.target.value as "student" | "mentor")}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                >
                  <option value="student">B.Tech Student</option>
                  <option value="mentor">Industry / Academic Mentor</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="student@university.edu"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Password (min 8 chars)</label>
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Strong password"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
              />
            </div>

            {role === "student" && (
              <>
                <div className="grid sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium mb-1">B.Tech Branch</label>
                    <select
                      value={branchCode}
                      onChange={(e) => setBranchCode(e.target.value)}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                    >
                      {(branches.length > 0
                        ? branches
                        : [
                            { code: "CSE", name: "Computer Science & Engineering" },
                            { code: "CSE_DS", name: "CSE (Data Science)" },
                            { code: "CSE_AIML", name: "CSE (AI & ML)" },
                            { code: "IT", name: "Information Technology" },
                            { code: "ECE", name: "Electronics & Communication" },
                            { code: "EEE", name: "Electrical & Electronics" },
                            { code: "MECH", name: "Mechanical Engineering" },
                            { code: "CIVIL", name: "Civil Engineering" },
                            { code: "CHEM", name: "Chemical Engineering" },
                            { code: "BIOTECH", name: "Biotechnology" },
                          ]
                      ).map((b) => (
                        <option key={b.code} value={b.code}>
                          {b.code} — {b.name}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-1">College (Optional)</label>
                    <input
                      value={collegeName}
                      onChange={(e) => setCollegeName(e.target.value)}
                      placeholder="JNTUH / NIT / Autonomous"
                      className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                    />
                  </div>
                </div>
                <div className="grid sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium mb-1">Current Year</label>
                    <select
                      value={currentYear}
                      onChange={(e) => setCurrentYear(Number(e.target.value))}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                    >
                      <option value={1}>1st Year</option>
                      <option value={2}>2nd Year</option>
                      <option value={3}>3rd Year</option>
                      <option value={4}>4th Year</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-1">Graduation Year</label>
                    <input
                      type="number"
                      min={2024}
                      max={2035}
                      value={graduationYear}
                      onChange={(e) => setGraduationYear(Number(e.target.value))}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                    />
                  </div>
                </div>
              </>
            )}

            <Button type="submit" loading={submitting} className="w-full">
              <UserPlus className="w-4 h-4" /> Create Account
            </Button>
          </form>

          <p className="text-center text-sm text-slate-600 dark:text-slate-400 mt-6">
            Already registered?{" "}
            <Link to="/login" className="text-brand-600 font-semibold hover:underline">
              Sign in
            </Link>
          </p>
        </Card>
      </div>
    </div>
  );
};

export const ForgotPasswordPage: React.FC = () => {
  const { showToast } = useToast();
  const [email, setEmail] = useState("");
  const [demoToken, setDemoToken] = useState<string | null>(null);
  const [resetToken, setResetToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [step, setStep] = useState<"request" | "reset">("request");
  const navigate = useNavigate();

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiRequest<{ message: string; demo_reset_token?: string }>(
        "/api/auth/forgot-password",
        { method: "POST", body: JSON.stringify({ email }) }
      );
      showToast("Reset Requested", res.message, "success");
      if (res.demo_reset_token) {
        setDemoToken(res.demo_reset_token);
        setResetToken(res.demo_reset_token);
      }
      setStep("reset");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const submitReset = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiRequest<{ message: string }>("/api/auth/reset-password", {
        method: "POST",
        body: JSON.stringify({ token: resetToken, new_password: newPassword }),
      });
      showToast("Password Updated", res.message, "success");
      navigate("/login");
    } catch (err) {
      showToast("Error", err instanceof Error ? err.message : "Reset failed", "error");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-slate-50 dark:bg-navy-950">
      <div className="w-full max-w-md space-y-4">
        <Link to="/login" className="inline-flex items-center gap-1.5 text-sm text-slate-600 dark:text-slate-400">
          <ArrowLeft className="w-4 h-4" /> Back to Sign In
        </Link>
        <Card className="p-6 sm:p-8">
          <div className="flex items-center gap-2 mb-4">
            <KeyRound className="w-5 h-5 text-brand-600" />
            <h1 className="text-xl font-bold">Password Recovery</h1>
          </div>
          {step === "request" ? (
            <form onSubmit={requestReset} className="space-y-4">
              <p className="text-sm text-slate-600 dark:text-slate-400">
                Enter your registered email to generate a password reset token.
              </p>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@college.edu"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
              />
              <Button type="submit" className="w-full">Send Reset Token</Button>
            </form>
          ) : (
            <form onSubmit={submitReset} className="space-y-4">
              {demoToken && (
                <div className="p-3 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-xs">
                  <strong>Demo Mode Token:</strong> {demoToken}
                </div>
              )}
              <div>
                <label className="block text-sm font-medium mb-1">Reset Token</label>
                <input
                  required
                  value={resetToken}
                  onChange={(e) => setResetToken(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">New Password</label>
                <input
                  type="password"
                  required
                  minLength={8}
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm"
                />
              </div>
              <Button type="submit" className="w-full">
                <MailCheck className="w-4 h-4" /> Update Password
              </Button>
            </form>
          )}
        </Card>
      </div>
    </div>
  );
};
