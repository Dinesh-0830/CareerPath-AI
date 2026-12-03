import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { ThemeProvider } from "@/contexts/ThemeContext";
import { LanguageProvider } from "@/contexts/LanguageContext";
import { ToastProvider } from "@/contexts/ToastContext";
import { AuthProvider, useAuth } from "@/contexts/AuthContext";
import { LoadingState } from "@/components/ui/Common";
import { LandingPage } from "@/pages/LandingPage";
import { ForgotPasswordPage, LoginPage, RegisterPage } from "@/pages/AuthPages";
import { DashboardPage } from "@/pages/DashboardPage";
import { ProfilePage } from "@/pages/ProfilePage";
import { AssessmentPage } from "@/pages/AssessmentPage";
import { CareerExplorerPage } from "@/pages/CareerExplorerPage";
import { RecommendationsPage } from "@/pages/RecommendationsPage";
import { SkillGapPage } from "@/pages/SkillGapPage";
import { LearningNavigatorPage } from "@/pages/LearningNavigatorPage";
import { CompanyExplorerPage } from "@/pages/CompanyExplorerPage";
import { SalaryIntelligencePage } from "@/pages/SalaryIntelligencePage";
import { JobsPage } from "@/pages/JobsPage";
import { ProjectExplorerPage } from "@/pages/ProjectExplorerPage";
import { ResumeAnalyzerPage } from "@/pages/ResumeAnalyzerPage";
import { InterviewPrepPage } from "@/pages/InterviewPrepPage";
import { AssistantPage } from "@/pages/AssistantPage";
import { HigherStudiesPage } from "@/pages/HigherStudiesPage";
import { CommunityPage } from "@/pages/CommunityPage";
import { AdminDashboardPage } from "@/pages/AdminDashboardPage";
import { CareerIntelligencePage } from "@/pages/CareerIntelligencePage";
import { CodingArenaPage } from "@/pages/CodingArenaPage";
import {
  PortfolioSharingPage,
  PublicPassportViewPage,
  SharedProgressViewPage,
} from "@/pages/PortfolioSharingPage";

const ProtectedRoute: React.FC<{ children: React.ReactNode; adminOnly?: boolean }> = ({
  children,
  adminOnly = false,
}) => {
  const { user, loading } = useAuth();
  if (loading) return <LoadingState message="Authenticating session..." />;
  if (!user) return <Navigate to="/login" replace />;
  if (adminOnly && user.role !== "admin") return <Navigate to="/dashboard" replace />;
  return <>{children}</>;
};

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <LanguageProvider>
        <ToastProvider>
          <AuthProvider>
            <BrowserRouter>
              <Routes>
                <Route path="/" element={<LandingPage />} />
                <Route path="/login" element={<LoginPage />} />
                <Route path="/register" element={<RegisterPage />} />
                <Route path="/forgot-password" element={<ForgotPasswordPage />} />
                <Route
                  path="/dashboard"
                  element={
                    <ProtectedRoute>
                      <DashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/profile"
                  element={
                    <ProtectedRoute>
                      <ProfilePage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/assessment"
                  element={
                    <ProtectedRoute>
                      <AssessmentPage />
                    </ProtectedRoute>
                  }
                />
                <Route path="/careers" element={<CareerExplorerPage />} />
                <Route
                  path="/recommendations"
                  element={
                    <ProtectedRoute>
                      <RecommendationsPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/skill-gap"
                  element={
                    <ProtectedRoute>
                      <SkillGapPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/learning"
                  element={
                    <ProtectedRoute>
                      <LearningNavigatorPage />
                    </ProtectedRoute>
                  }
                />
                <Route path="/companies" element={<CompanyExplorerPage />} />
                <Route path="/salaries" element={<SalaryIntelligencePage />} />
                <Route path="/jobs" element={<JobsPage />} />
                <Route path="/projects" element={<ProjectExplorerPage />} />
                <Route
                  path="/resume"
                  element={
                    <ProtectedRoute>
                      <ResumeAnalyzerPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/interviews"
                  element={
                    <ProtectedRoute>
                      <InterviewPrepPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/assistant"
                  element={
                    <ProtectedRoute>
                      <AssistantPage />
                    </ProtectedRoute>
                  }
                />
                <Route path="/higher-studies" element={<HigherStudiesPage />} />
                <Route path="/community" element={<CommunityPage />} />
                <Route
                  path="/career-twin"
                  element={
                    <ProtectedRoute>
                      <CareerIntelligencePage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/coding-arena"
                  element={
                    <ProtectedRoute>
                      <CodingArenaPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/passport"
                  element={
                    <ProtectedRoute>
                      <PortfolioSharingPage />
                    </ProtectedRoute>
                  }
                />
                <Route path="/portfolio/:slug" element={<PublicPassportViewPage />} />
                <Route path="/shared-progress/:token" element={<SharedProgressViewPage />} />
                <Route
                  path="/admin"
                  element={
                    <ProtectedRoute adminOnly>
                      <AdminDashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </BrowserRouter>
          </AuthProvider>
        </ToastProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
};

export default App;
