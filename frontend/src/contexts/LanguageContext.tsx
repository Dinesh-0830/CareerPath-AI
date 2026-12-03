import React, { createContext, useContext, useState } from "react";

export type Language = "en" | "te";

const TRANSLATIONS: Record<Language, Record<string, string>> = {
  en: {
    brand: "CareerPath AI",
    tagline: "AI-Powered Career Navigation for Every B.Tech Student",
    nav_dashboard: "Dashboard",
    nav_profile: "Student Profile",
    nav_assessment: "Career Assessment",
    nav_explorer: "Career Explorer",
    nav_recommendations: "AI Recommendations",
    nav_skill_gap: "Skill Gap Analyzer",
    nav_learning: "Learning Navigator",
    nav_companies: "Company Explorer",
    nav_salaries: "Salary Intelligence",
    nav_projects: "Project Explorer",
    nav_resume: "Resume Analyzer",
    nav_jobs: "Jobs & Internships",
    nav_interviews: "Interview Prep",
    nav_higher_studies: "Higher Studies & Govt",
    nav_assistant: "AI Career Assistant",
    nav_community: "Mentors & Community",
    nav_twin: "AI Twin & Insights",
    nav_coding: "Coding & GitHub",
    nav_passport: "Passport & Sharing",
    nav_admin: "Admin Console",
    login: "Sign In",
    register: "Get Started",
    logout: "Sign Out",
    hero_title: "Navigate Your B.Tech Career with Explainable AI Intelligence",
    hero_subtitle:
      "Personalized career roadmaps, hybrid ML role matching, skill-gap radar analysis, curated engineering projects, ATS resume feedback, and Telugu + English AI mentoring.",
    explore_careers: "Explore Careers",
    take_assessment: "Start Assessment",
    demo_banner: "Demo & Sample Data Notice: Seeded records are clearly marked; external APIs run in local/demo mode when keys are absent.",
  },
  te: {
    brand: "కెరీర్‌పాత్ AI (CareerPath AI)",
    tagline: "ప్రతి B.Tech విద్యార్థికి AI ఆధారిత వ్యక్తిగత కెరీర్ మార్గదర్శి",
    nav_dashboard: "డ్యాష్‌బోర్డ్",
    nav_profile: "విద్యార్థి ప్రొఫైల్",
    nav_assessment: "కెరీర్ అసెస్‌మెంట్",
    nav_explorer: "కెరీర్ ఎక్స్‌ప్లోరర్",
    nav_recommendations: "AI సిఫార్సులు",
    nav_skill_gap: "స్కిల్ గ్యాప్ విశ్లేషణ",
    nav_learning: "లెర్నింగ్ నావిగేటర్",
    nav_companies: "కంపెనీ ఎక్స్‌ప్లోరర్",
    nav_salaries: "జీతాల సమాచారం",
    nav_projects: "ప్రాజెక్ట్ ఎక్స్‌ప్లోరర్",
    nav_resume: "రెజ్యూమ్ విశ్లేషణ",
    nav_jobs: "ఉద్యోగాలు & ఇంటర్న్‌షిప్‌లు",
    nav_interviews: "ఇంటర్వ్యూ తయారీ",
    nav_higher_studies: "ఉన్నత విద్య & ప్రభుత్వ ఉద్యోగాలు",
    nav_assistant: "AI కెరీర్ అసిస్టెంట్",
    nav_community: "మెంటర్లు & కమ్యూనిటీ",
    nav_twin: "AI కెరీర్ ట్విన్",
    nav_coding: "కోడింగ్ & GitHub",
    nav_passport: "పాస్‌పోర్ట్ & షేరింగ్",
    nav_admin: "అడ్మిన్ కన్సోల్",
    login: "లాగిన్",
    register: "ప్రారంభించండి",
    logout: "లాగ్అవుట్",
    hero_title: "మీ B.Tech కెరీర్‌ను AI మార్గదర్శకత్వంతో నిర్మించుకోండి",
    hero_subtitle:
      "మీ బ్రాంచ్, నైపుణ్యాలు మరియు ఆసక్తుల ఆధారంగా వ్యక్తిగత కెరీర్ రోడ్‌మ్యాప్, స్కిల్ గ్యాప్ విశ్లేషణ, ఇంజనీరింగ్ ప్రాజెక్టులు, రెజ్యూమ్ చెక్ మరియు తెలుగు + ఇంగ్లీష్ AI సలహాలు.",
    explore_careers: "కెరీర్‌లను చూడండి",
    take_assessment: "అసెస్‌మెంట్ ప్రారంభించండి",
    demo_banner: "డెమో గమనిక: నమూనా డేటా స్పష్టంగా గుర్తించబడింది; బాహ్య API కీలు లేనప్పుడు లోకల్ డెమో మోడ్ పనిచేస్తుంది.",
  },
};

interface LanguageContextValue {
  language: Language;
  setLanguage: (lang: Language) => void;
  toggleLanguage: () => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextValue | undefined>(undefined);

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [language, setLangState] = useState<Language>(() => {
    const saved = localStorage.getItem("careerpath_lang");
    return saved === "te" ? "te" : "en";
  });

  const setLanguage = (lang: Language) => {
    setLangState(lang);
    localStorage.setItem("careerpath_lang", lang);
  };

  const toggleLanguage = () => setLanguage(language === "en" ? "te" : "en");

  const t = (key: string) => TRANSLATIONS[language][key] || TRANSLATIONS.en[key] || key;

  return (
    <LanguageContext.Provider value={{ language, setLanguage, toggleLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export function useLanguage(): LanguageContextValue {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error("useLanguage must be used within LanguageProvider");
  return ctx;
}
