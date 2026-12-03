export type UserRole = "student" | "admin" | "mentor";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  is_email_verified: boolean;
  avatar_url?: string | null;
  preferred_language: "en" | "te";
  last_login_at?: string | null;
}

export interface Branch {
  id: string;
  code: string;
  name: string;
  short_name: string;
  description: string;
  core_focus: string;
  is_active: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
  email_verification_demo_token?: string | null;
}
