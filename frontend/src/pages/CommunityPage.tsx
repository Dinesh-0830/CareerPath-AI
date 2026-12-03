import React, { useEffect, useState } from "react";
import {
  BarChart3,
  Bookmark,
  Calendar,
  ExternalLink,
  ListChecks,
  MessageCircle,
  Newspaper,
  ThumbsUp,
  Trophy,
  UserCheck,
  Users,
} from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiRequest } from "@/services/api";
import { useAuth } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";
import { AppShell } from "@/components/layout/AppShell";
import { Badge, Button, Card, LoadingState, Modal } from "@/components/ui/Common";

interface MentorItem {
  id: string;
  full_name: string;
  headline: string;
  company: string;
  years_experience: number;
  branches: string[];
  expertise_areas: string[];
  bio: string;
  availability: string;
  is_sample: boolean;
}

interface BookingItem {
  id: string;
  mentor_name: string;
  session_date: string;
  time_slot: string;
  topic: string;
  status: string;
  rating?: number | null;
}

interface HackathonItem {
  id: string;
  title: string;
  organizer: string;
  category: string;
  mode: string;
  location: string;
  eligible_branches: string[];
  eligibility: string;
  team_size: string;
  registration_deadline: string;
  official_url: string;
  description: string;
  is_bookmarked: boolean;
  data_status: string;
}

interface TeamItem {
  id: string;
  name: string;
  project_topic: string;
  branch_preference: string;
  needed_skills: string[];
  max_members: number;
  current_members: number;
  description: string;
}

interface WorkspaceData {
  team: { id: string; name: string; project_topic: string };
  progress_pct: number;
  members: Array<{ id: string; member_name: string; role_in_team: string }>;
  tasks: Array<{ id: string; title: string; assignee_name?: string; deadline?: string; priority: string; status: string }>;
  resources: Array<{ id: string; title: string; url: string; added_by: string }>;
}

interface LeaderboardEntry {
  rank: number;
  display_name: string;
  branch_code: string;
  college_name: string;
  coding_solved: number;
  projects_completed: number;
  courses_completed: number;
  skills_developed: number;
  verified_achievements: number;
  preparation_index: number;
}

interface ForumPostItem {
  id: string;
  author_name: string;
  branch_code?: string;
  category: string;
  title: string;
  content: string;
  upvotes: number;
  comments: Array<{ id: string; author_name: string; content: string }>;
}

interface PlacementItem {
  id: string;
  branch_code: string;
  placement_rate_pct: number;
  median_lpa: number;
}

interface NewsItem {
  id: string;
  title: string;
  category: string;
  summary: string;
  published_date: string;
  data_status: string;
}

export const CommunityPage: React.FC = () => {
  const { user } = useAuth();
  const { showToast } = useToast();
  const [tab, setTab] = useState<"mentors" | "teams" | "hackathons" | "leaderboard" | "forum" | "placements">("mentors");

  const [mentors, setMentors] = useState<MentorItem[]>([]);
  const [bookings, setBookings] = useState<BookingItem[]>([]);
  const [bookingMentor, setBookingMentor] = useState<MentorItem | null>(null);
  const [bookDate, setBookDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [bookSlot, setBookSlot] = useState("Saturday 5:00 PM IST");
  const [bookTopic, setBookTopic] = useState("");
  const [feedbackBookingId, setFeedbackBookingId] = useState<string | null>(null);
  const [fbRating, setFbRating] = useState(5);
  const [fbText, setFbText] = useState("");

  const [hackathons, setHackathons] = useState<HackathonItem[]>([]);
  const [hackCategory, setHackCategory] = useState("");
  const [hackMode, setHackMode] = useState("");

  const [teams, setTeams] = useState<TeamItem[]>([]);
  const [teammates, setTeammates] = useState<Array<{ full_name: string; branch_code: string; current_year: number; skills: string[] }>>([]);
  const [skillFilter, setSkillFilter] = useState("");
  const [workspace, setWorkspace] = useState<WorkspaceData | null>(null);
  const [wsTaskTitle, setWsTaskTitle] = useState("");
  const [wsResTitle, setWsResTitle] = useState("");
  const [wsResUrl, setWsResUrl] = useState("");

  const [teamName, setTeamName] = useState("");
  const [teamTopic, setTeamTopic] = useState("");
  const [teamSkills, setTeamSkills] = useState("Python, React.js");
  const [teamDesc, setTeamDesc] = useState("");

  const [lbPeriod, setLbPeriod] = useState<"weekly" | "monthly" | "all">("all");
  const [lbBranch, setLbBranch] = useState("");
  const [leaderboard, setLeaderboard] = useState<{ scoring_formula: string; entries: LeaderboardEntry[] } | null>(null);

  const [posts, setPosts] = useState<ForumPostItem[]>([]);
  const [postTitle, setPostTitle] = useState("");
  const [postContent, setPostContent] = useState("");
  const [commentMap, setCommentMap] = useState<Record<string, string>>({});
  const [placements, setPlacements] = useState<PlacementItem[]>([]);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(true);

  const loadAll = async () => {
    setLoading(true);
    try {
      const hParams = new URLSearchParams();
      if (hackCategory) hParams.set("category", hackCategory);
      if (hackMode) hParams.set("mode", hackMode);
      const lbParams = new URLSearchParams({ period: lbPeriod });
      if (lbBranch) lbParams.set("branch", lbBranch);

      const [m, b, h, t, lb, p, pl, nw] = await Promise.all([
        apiRequest<MentorItem[]>("/api/mentors"),
        user ? apiRequest<BookingItem[]>("/api/student-services/mentor-bookings").catch(() => []) : Promise.resolve([]),
        apiRequest<HackathonItem[]>(`/api/arena/hackathons?${hParams.toString()}`),
        apiRequest<TeamItem[]>("/api/community/teams"),
        apiRequest<typeof leaderboard>(`/api/arena/leaderboard?${lbParams.toString()}`),
        apiRequest<ForumPostItem[]>("/api/community/posts"),
        apiRequest<PlacementItem[]>("/api/community/placements"),
        apiRequest<NewsItem[]>("/api/community/news"),
      ]);
      setMentors(m);
      setBookings(b);
      setHackathons(h);
      setTeams(t);
      setLeaderboard(lb);
      setPosts(p);
      setPlacements(pl);
      setNews(nw);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAll();
  }, [hackCategory, hackMode, lbPeriod, lbBranch, user]);

  const submitBooking = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user || !bookingMentor) return showToast("Sign in required", "Sign in to book a mentor.", "info");
    try {
      await apiRequest("/api/student-services/mentor-bookings", {
        method: "POST",
        body: JSON.stringify({ mentor_id: bookingMentor.id, session_date: bookDate, time_slot: bookSlot, topic: bookTopic }),
      });
      setBookingMentor(null);
      setBookTopic("");
      showToast("Session Booked", "Confirmation added to your notifications.", "success");
      await loadAll();
    } catch (err) {
      showToast("Booking Error", err instanceof Error ? err.message : "Failed", "error");
    }
  };

  const cancelBooking = async (id: string) => {
    await apiRequest(`/api/student-services/mentor-bookings/${id}/cancel`, { method: "PATCH" });
    showToast("Cancelled", "Mentor session booking cancelled.", "info");
    await loadAll();
  };

  const submitMentorFeedback = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!feedbackBookingId) return;
    await apiRequest(`/api/student-services/mentor-bookings/${feedbackBookingId}/feedback`, {
      method: "PATCH",
      body: JSON.stringify({ rating: fbRating, student_feedback: fbText }),
    });
    setFeedbackBookingId(null);
    setFbText("");
    showToast("Feedback Submitted", "Thank you for rating your mentor session.", "success");
    await loadAll();
  };

  const toggleHackathonBookmark = async (id: string) => {
    if (!user) return showToast("Sign in required", "Sign in to bookmark events.", "info");
    const res = await apiRequest<{ bookmarked: boolean }>(`/api/arena/hackathons/${id}/bookmark`, { method: "POST" });
    showToast(res.bookmarked ? "Event Saved" : "Removed", res.bookmarked ? "Deadline reminder enabled." : "Bookmark removed.", "info");
    await loadAll();
  };

  const openWorkspace = async (teamId: string) => {
    const ws = await apiRequest<WorkspaceData>(`/api/arena/teams/${teamId}/workspace`);
    setWorkspace(ws);
  };

  const addWorkspaceTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspace || !wsTaskTitle.trim() || !user) return;
    await apiRequest(`/api/arena/teams/${workspace.team.id}/tasks`, {
      method: "POST",
      body: JSON.stringify({ title: wsTaskTitle.trim(), assignee_name: user.full_name, priority: "medium" }),
    });
    setWsTaskTitle("");
    await openWorkspace(workspace.team.id);
  };

  const cycleTaskStatus = async (taskId: string, current: string) => {
    if (!workspace || !user) return;
    const next = current === "todo" ? "in_progress" : current === "in_progress" ? "done" : "todo";
    await apiRequest(`/api/arena/teams/tasks/${taskId}`, { method: "PATCH", body: JSON.stringify({ status: next }) });
    await openWorkspace(workspace.team.id);
  };

  const addWorkspaceResource = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!workspace || !wsResTitle.trim() || !wsResUrl.trim() || !user) return;
    await apiRequest(`/api/arena/teams/${workspace.team.id}/resources`, {
      method: "POST",
      body: JSON.stringify({ title: wsResTitle.trim(), url: wsResUrl.trim(), resource_type: "link" }),
    });
    setWsResTitle("");
    setWsResUrl("");
    await openWorkspace(workspace.team.id);
  };

  const searchTeammates = async () => {
    if (!user) return showToast("Sign in required", "Sign in to search teammates.", "info");
    const res = await apiRequest<typeof teammates>(
      `/api/arena/teams/find-teammates?needed_skill=${encodeURIComponent(skillFilter)}`
    );
    setTeammates(res);
  };

  const createTeam = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return showToast("Sign in required", "Sign in to create a team.", "info");
    await apiRequest("/api/community/teams", {
      method: "POST",
      body: JSON.stringify({
        name: teamName,
        project_topic: teamTopic,
        needed_skills: teamSkills.split(",").map((s) => s.trim()).filter(Boolean),
        description: teamDesc,
      }),
    });
    setTeamName("");
    setTeamTopic("");
    setTeamDesc("");
    showToast("Team Created", "Workspace ready.", "success");
    await loadAll();
  };

  const joinTeam = async (teamId: string) => {
    if (!user) return showToast("Sign in required", "Sign in to join a team.", "info");
    const res = await apiRequest<{ message: string }>(`/api/community/teams/${teamId}/join`, { method: "POST" });
    showToast("Team Update", res.message, "success");
    await loadAll();
  };

  const createPost = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) return showToast("Sign in required", "Sign in to post.", "info");
    await apiRequest("/api/community/posts", { method: "POST", body: JSON.stringify({ title: postTitle, content: postContent }) });
    setPostTitle("");
    setPostContent("");
    await loadAll();
  };

  const upvote = async (id: string) => {
    if (!user) return;
    await apiRequest(`/api/community/posts/${id}/upvote`, { method: "POST" });
    await loadAll();
  };

  const addComment = async (id: string) => {
    const content = (commentMap[id] || "").trim();
    if (!user || !content) return;
    await apiRequest(`/api/community/posts/${id}/comments`, { method: "POST", body: JSON.stringify({ content }) });
    setCommentMap((p) => ({ ...p, [id]: "" }));
    await loadAll();
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Users className="w-6 h-6 text-brand-600" /> Mentors, Teams, Hackathons, Leaderboard & Community
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Book mentor sessions, collaborate in project workspaces, discover hackathons, and track peer preparation metrics.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Button size="sm" variant={tab === "mentors" ? "primary" : "outline"} onClick={() => setTab("mentors")}><UserCheck className="w-4 h-4" /> Mentors & Booking</Button>
          <Button size="sm" variant={tab === "teams" ? "primary" : "outline"} onClick={() => setTab("teams")}><ListChecks className="w-4 h-4" /> Team Workspaces</Button>
          <Button size="sm" variant={tab === "hackathons" ? "primary" : "outline"} onClick={() => setTab("hackathons")}><Calendar className="w-4 h-4" /> Hackathon Finder</Button>
          <Button size="sm" variant={tab === "leaderboard" ? "primary" : "outline"} onClick={() => setTab("leaderboard")}><Trophy className="w-4 h-4" /> Leaderboard</Button>
          <Button size="sm" variant={tab === "forum" ? "primary" : "outline"} onClick={() => setTab("forum")}><MessageCircle className="w-4 h-4" /> Forum</Button>
          <Button size="sm" variant={tab === "placements" ? "primary" : "outline"} onClick={() => setTab("placements")}><BarChart3 className="w-4 h-4" /> Placements & News</Button>
        </div>

        {loading ? (
          <LoadingState message="Loading community & collaboration hub..." />
        ) : tab === "mentors" ? (
          <div className="space-y-6">
            <div className="grid md:grid-cols-2 gap-5">
              {mentors.map((m) => (
                <Card key={m.id} className="space-y-3">
                  <div className="flex items-center justify-between">
                    <Badge variant="blue">{m.years_experience}+ yrs exp</Badge>
                    {m.is_sample && <Badge variant="amber">Sample Mentor</Badge>}
                  </div>
                  <div>
                    <h3 className="font-bold text-lg">{m.full_name}</h3>
                    <p className="text-xs font-medium text-brand-600">{m.headline} · {m.company}</p>
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-300">{m.bio}</p>
                  <div className="flex flex-wrap gap-1.5">{m.expertise_areas.map((ex) => <Badge key={ex} variant="cyan">{ex}</Badge>)}</div>
                  <div className="flex items-center justify-between pt-2">
                    <span className="text-xs text-slate-500">{m.availability}</span>
                    <Button size="sm" onClick={() => setBookingMentor(m)}>Book 1:1 Session</Button>
                  </div>
                </Card>
              ))}
            </div>
            {bookings.length > 0 && (
              <Card>
                <h2 className="font-semibold mb-3">My Mentor Session Bookings</h2>
                <div className="space-y-2 text-xs">
                  {bookings.map((b) => (
                    <div key={b.id} className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <span className="font-semibold">{b.mentor_name}</span> — {b.topic} ({b.session_date} · {b.time_slot})
                        {b.rating && <span className="ml-2 text-amber-600">★ {b.rating}/5</span>}
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant={b.status === "cancelled" ? "rose" : "green"}>{b.status}</Badge>
                        {b.status === "confirmed" && (
                          <>
                            <Button size="sm" variant="outline" onClick={() => setFeedbackBookingId(b.id)}>Feedback</Button>
                            <Button size="sm" variant="danger" onClick={() => cancelBooking(b.id)}>Cancel</Button>
                          </>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>
        ) : tab === "teams" ? (
          <div className="space-y-6">
            <Card className="flex flex-wrap gap-3 items-center">
              <input value={skillFilter} onChange={(e) => setSkillFilter(e.target.value)} placeholder="Find teammates by skill (e.g. Python, React.js)..." className="flex-1 min-w-[220px] px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm" />
              <Button size="sm" variant="outline" onClick={searchTeammates}>Search Complementary Teammates</Button>
            </Card>
            {teammates.length > 0 && (
              <div className="grid sm:grid-cols-3 gap-3">
                {teammates.map((tm) => (
                  <Card key={tm.full_name} className="p-4 text-xs">
                    <p className="font-bold text-sm">{tm.full_name}</p>
                    <p className="text-slate-500">{tm.branch_code} · Year {tm.current_year}</p>
                    <p className="mt-1">Skills: {tm.skills.join(", ") || "Listed in profile"}</p>
                  </Card>
                ))}
              </div>
            )}
            <div className="grid lg:grid-cols-3 gap-6">
              <Card>
                <h2 className="font-semibold mb-3">Create Project Team</h2>
                <form onSubmit={createTeam} className="space-y-3 text-sm">
                  <input required value={teamName} onChange={(e) => setTeamName(e.target.value)} placeholder="Team Name" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <input required value={teamTopic} onChange={(e) => setTeamTopic(e.target.value)} placeholder="Project Topic" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <input value={teamSkills} onChange={(e) => setTeamSkills(e.target.value)} placeholder="Needed Skills" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <textarea required rows={3} value={teamDesc} onChange={(e) => setTeamDesc(e.target.value)} placeholder="Goals & roles..." className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <Button type="submit" className="w-full">Create Team</Button>
                </form>
              </Card>
              <div className="lg:col-span-2 grid sm:grid-cols-2 gap-4">
                {teams.map((t) => (
                  <Card key={t.id} className="space-y-3">
                    <div className="flex justify-between text-xs">
                      <Badge variant="cyan">{t.branch_preference}</Badge>
                      <span>{t.current_members}/{t.max_members} members</span>
                    </div>
                    <h3 className="font-bold">{t.name}</h3>
                    <p className="text-xs text-brand-600">{t.project_topic}</p>
                    <p className="text-xs text-slate-500">{t.description}</p>
                    <div className="flex gap-2">
                      <Button size="sm" variant="outline" className="flex-1" onClick={() => openWorkspace(t.id)}>Open Workspace</Button>
                      <Button size="sm" onClick={() => joinTeam(t.id)}>Join</Button>
                    </div>
                  </Card>
                ))}
              </div>
            </div>
          </div>
        ) : tab === "hackathons" ? (
          <div className="space-y-5">
            <Card className="flex flex-wrap gap-3">
              <select value={hackCategory} onChange={(e) => setHackCategory(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                <option value="">All Event Categories</option>
                <option value="hackathon">Hackathons</option>
                <option value="coding_competition">Coding Competitions</option>
                <option value="innovation_challenge">Innovation Challenges</option>
                <option value="college_event">College-Level Events</option>
              </select>
              <select value={hackMode} onChange={(e) => setHackMode(e.target.value)} className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-sm">
                <option value="">Online & Offline</option>
                <option value="online">Online</option>
                <option value="offline">Offline</option>
                <option value="hybrid">Hybrid</option>
              </select>
            </Card>
            <div className="grid md:grid-cols-2 gap-5">
              {hackathons.map((h) => (
                <Card key={h.id} className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex gap-1.5">
                      <Badge variant="blue">{h.category.replace(/_/g, " ")}</Badge>
                      <Badge variant="cyan">{h.mode}</Badge>
                    </div>
                    <Badge variant={h.data_status === "verified_external" ? "green" : "amber"}>{h.data_status}</Badge>
                  </div>
                  <h3 className="font-bold text-lg">{h.title}</h3>
                  <p className="text-xs text-brand-600">{h.organizer} · {h.location} · Team: {h.team_size}</p>
                  <p className="text-xs text-slate-600 dark:text-slate-300">{h.description}</p>
                  <p className="text-xs text-slate-500"><strong>Eligibility:</strong> {h.eligibility} · <strong>Deadline:</strong> {h.registration_deadline}</p>
                  <div className="flex gap-2">
                    <a href={h.official_url} target="_blank" rel="noreferrer" className="flex-1">
                      <Button size="sm" className="w-full">Official Registration <ExternalLink className="w-3.5 h-3.5" /></Button>
                    </a>
                    <Button size="sm" variant={h.is_bookmarked ? "secondary" : "outline"} onClick={() => toggleHackathonBookmark(h.id)}>
                      <Bookmark className="w-4 h-4" />
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        ) : tab === "leaderboard" && leaderboard ? (
          <div className="space-y-5">
            <Card className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap gap-2">
                {(["all", "monthly", "weekly"] as const).map((p) => (
                  <Button key={p} size="sm" variant={lbPeriod === p ? "primary" : "outline"} onClick={() => setLbPeriod(p)}>
                    {p === "all" ? "All-Time" : p === "monthly" ? "Monthly" : "Weekly"}
                  </Button>
                ))}
                <select value={lbBranch} onChange={(e) => setLbBranch(e.target.value)} className="px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs">
                  <option value="">All Branches</option>
                  {["CSE", "CSE_DS", "CSE_AIML", "IT", "ECE", "EEE", "MECH", "CIVIL"].map((b) => <option key={b} value={b}>{b}</option>)}
                </select>
              </div>
              <span className="text-xs text-slate-500">Privacy-safe names · No gamification</span>
            </Card>
            <Card className="text-xs text-slate-600 dark:text-slate-300">{leaderboard.scoring_formula}</Card>
            <Card className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="text-xs uppercase text-slate-500 border-b border-slate-200 dark:border-slate-800">
                  <tr>
                    <th className="py-2 pr-4">Rank</th>
                    <th className="py-2 pr-4">Student</th>
                    <th className="py-2 pr-4">Branch / College</th>
                    <th className="py-2 pr-4">Coding</th>
                    <th className="py-2 pr-4">Projects</th>
                    <th className="py-2 pr-4">Courses</th>
                    <th className="py-2 pr-4">Skills</th>
                    <th className="py-2 pr-4">Prep Index</th>
                  </tr>
                </thead>
                <tbody>
                  {leaderboard.entries.map((e) => (
                    <tr key={e.rank + e.display_name} className="border-b border-slate-100 dark:border-slate-800/60">
                      <td className="py-2.5 pr-4 font-bold">#{e.rank}</td>
                      <td className="py-2.5 pr-4 font-medium">{e.display_name}</td>
                      <td className="py-2.5 pr-4 text-xs">{e.branch_code} · {e.college_name}</td>
                      <td className="py-2.5 pr-4">{e.coding_solved}</td>
                      <td className="py-2.5 pr-4">{e.projects_completed}</td>
                      <td className="py-2.5 pr-4">{e.courses_completed}</td>
                      <td className="py-2.5 pr-4">{e.skills_developed}</td>
                      <td className="py-2.5 pr-4 font-bold text-brand-600">{e.preparation_index}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Card>
          </div>
        ) : tab === "forum" ? (
          <div className="grid lg:grid-cols-3 gap-6">
            <Card>
              <h2 className="font-semibold mb-3">Ask the Community</h2>
              <form onSubmit={createPost} className="space-y-3 text-sm">
                <input required value={postTitle} onChange={(e) => setPostTitle(e.target.value)} placeholder="Title..." className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                <textarea required rows={4} value={postContent} onChange={(e) => setPostContent(e.target.value)} placeholder="Content..." className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                <Button type="submit" className="w-full">Publish Post</Button>
              </form>
            </Card>
            <div className="lg:col-span-2 space-y-4">
              {posts.map((p) => (
                <Card key={p.id} className="space-y-3">
                  <div className="flex justify-between">
                    <Badge variant="blue">{p.category}</Badge>
                    <button onClick={() => upvote(p.id)} className="text-xs font-semibold text-brand-600 flex items-center gap-1"><ThumbsUp className="w-3.5 h-3.5" /> {p.upvotes}</button>
                  </div>
                  <h3 className="font-bold">{p.title}</h3>
                  <p className="text-xs text-slate-600 dark:text-slate-300">{p.content}</p>
                  <div className="space-y-1.5 pt-2 border-t border-slate-100 dark:border-slate-800">
                    {p.comments.map((c) => <div key={c.id} className="text-xs bg-slate-50 dark:bg-navy-950/60 p-2 rounded-lg"><strong>{c.author_name}:</strong> {c.content}</div>)}
                    <div className="flex gap-2">
                      <input value={commentMap[p.id] || ""} onChange={(e) => setCommentMap((m) => ({ ...m, [p.id]: e.target.value }))} placeholder="Reply..." className="flex-1 px-3 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950 text-xs" />
                      <Button size="sm" variant="outline" onClick={() => addComment(p.id)}>Reply</Button>
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            <Card>
              <div className="flex justify-between mb-3"><h2 className="font-semibold">Placement Benchmarks</h2><Badge variant="amber">Seeded Sample</Badge></div>
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={placements}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                    <XAxis dataKey="branch_code" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="placement_rate_pct" name="Placement %" fill="#2563EB" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="median_lpa" name="Median LPA" fill="#06B6D4" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>
            <div className="grid md:grid-cols-3 gap-4">
              {news.map((n) => (
                <Card key={n.id} className="space-y-2 text-xs">
                  <div className="flex justify-between"><Badge variant="blue">{n.category}</Badge><Badge variant="amber">{n.data_status}</Badge></div>
                  <h3 className="font-bold text-sm">{n.title}</h3>
                  <p className="text-slate-600 dark:text-slate-400">{n.summary}</p>
                </Card>
              ))}
            </div>
          </div>
        )}

        {/* Mentor Booking Modal */}
        <Modal open={Boolean(bookingMentor)} title={`Book Session — ${bookingMentor?.full_name || ""}`} onClose={() => setBookingMentor(null)}>
          <form onSubmit={submitBooking} className="space-y-3 text-sm">
            <div>
              <label className="block text-xs font-medium mb-1">Session Date</label>
              <input type="date" required value={bookDate} onChange={(e) => setBookDate(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Preferred Time Slot</label>
              <input required value={bookSlot} onChange={(e) => setBookSlot(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Discussion Topic</label>
              <input required value={bookTopic} onChange={(e) => setBookTopic(e.target.value)} placeholder="e.g. Resume review & system design guidance" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            </div>
            <Button type="submit" className="w-full">Confirm Booking</Button>
          </form>
        </Modal>

        {/* Mentor Feedback Modal */}
        <Modal open={Boolean(feedbackBookingId)} title="Submit Session Feedback" onClose={() => setFeedbackBookingId(null)}>
          <form onSubmit={submitMentorFeedback} className="space-y-3 text-sm">
            <div>
              <label className="block text-xs font-medium mb-1">Rating (1 to 5)</label>
              <select value={fbRating} onChange={(e) => setFbRating(Number(e.target.value))} className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950">
                {[5, 4, 3, 2, 1].map((r) => <option key={r} value={r}>{r} Stars</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Feedback</label>
              <textarea required rows={3} value={fbText} onChange={(e) => setFbText(e.target.value)} placeholder="How helpful was the mentor session?" className="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
            </div>
            <Button type="submit" className="w-full">Submit Feedback</Button>
          </form>
        </Modal>

        {/* Team Collaboration Workspace Modal */}
        <Modal open={Boolean(workspace)} title={workspace ? `Workspace: ${workspace.team.name}` : ""} onClose={() => setWorkspace(null)}>
          {workspace && (
            <div className="space-y-4 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-semibold">{workspace.team.project_topic}</span>
                <Badge variant="green">Progress: {workspace.progress_pct}%</Badge>
              </div>
              <div>
                <p className="font-semibold mb-1.5">Tasks (Click status badge to advance)</p>
                <div className="space-y-1.5">
                  {workspace.tasks.map((t) => (
                    <div key={t.id} className="p-2.5 rounded-xl bg-slate-50 dark:bg-navy-950/60 flex items-center justify-between gap-2">
                      <span>{t.title} ({t.assignee_name})</span>
                      <button onClick={() => cycleTaskStatus(t.id, t.status)}>
                        <Badge variant={t.status === "done" ? "green" : t.status === "in_progress" ? "amber" : "slate"}>{t.status}</Badge>
                      </button>
                    </div>
                  ))}
                </div>
                <form onSubmit={addWorkspaceTask} className="flex gap-2 mt-2">
                  <input value={wsTaskTitle} onChange={(e) => setWsTaskTitle(e.target.value)} placeholder="New task..." className="flex-1 px-2.5 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <Button size="sm" type="submit">Add Task</Button>
                </form>
              </div>
              <div className="pt-2 border-t border-slate-200 dark:border-slate-800">
                <p className="font-semibold mb-1.5">Shared Resources</p>
                <ul className="space-y-1">
                  {workspace.resources.map((r) => (
                    <li key={r.id}>
                      <a href={r.url} target="_blank" rel="noreferrer" className="text-brand-600 hover:underline">{r.title}</a> (by {r.added_by})
                    </li>
                  ))}
                </ul>
                <form onSubmit={addWorkspaceResource} className="flex gap-2 mt-2">
                  <input value={wsResTitle} onChange={(e) => setWsResTitle(e.target.value)} placeholder="Resource title" className="flex-1 px-2.5 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <input value={wsResUrl} onChange={(e) => setWsResUrl(e.target.value)} placeholder="https://..." className="flex-1 px-2.5 py-1.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-navy-950" />
                  <Button size="sm" type="submit">Share</Button>
                </form>
              </div>
            </div>
          )}
        </Modal>
      </div>
    </AppShell>
  );
};
