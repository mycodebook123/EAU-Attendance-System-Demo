import { useEffect, useRef, useState } from "react";
import { useAuth } from "@/hooks/useAuth";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { toast } from "sonner";
import { BookOpen, Building2, Network, ShieldCheck } from "lucide-react";
import eauLogo from "@/assets/eau-logo.png";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

// Demo accounts created by backend/seed.py
const DEMO_ACCOUNTS = [
  {
    label: "Admin",
    description: "Full system view",
    username: "admin",
    password: "admin123",
    icon: ShieldCheck,
  },
  {
    label: "Dean",
    description: "One programme",
    username: "dean1",
    password: "dean123",
    icon: Building2,
  },
  {
    label: "Dept. Head",
    description: "One department",
    username: "head1",
    password: "head123",
    icon: Network,
  },
  {
    label: "Teacher",
    description: "Log attendance",
    username: "teacher1",
    password: "teacher123",
    icon: BookOpen,
  },
];

const Login = () => {
  const { login } = useAuth();
  const [loading, setLoading] = useState(false);
  const [activeDemo, setActiveDemo] = useState<string | null>(null);
  const [slowServer, setSlowServer] = useState(false);
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const slowTimer = useRef<ReturnType<typeof setTimeout>>();

  // The demo backend sleeps when idle (free hosting). Wake it up as soon as
  // the page opens, so it is ready by the time the visitor clicks.
  useEffect(() => {
    fetch(`${API_BASE_URL}/semesters/`).catch(() => {});
  }, []);

  const signIn = async (user: string, pass: string, demoLabel?: string) => {
    setLoading(true);
    setActiveDemo(demoLabel ?? null);
    slowTimer.current = setTimeout(() => setSlowServer(true), 4000);
    try {
      await login(user, pass);
      const role = localStorage.getItem("user_role");
      toast.success("Logged in successfully");
      if (role === "admin" || role === "dean" || role === "dept_head") {
        window.location.href = "/admin";
      } else if (role === "teacher") {
        window.location.href = "/teacher";
      } else if (role === "student") {
        window.location.href = "/student";
      } else if (role === "parent") {
        window.location.href = "/parent";
      } else {
        window.location.href = "/teacher";
      }
    } catch (err: any) {
      toast.error(
        demoLabel
          ? "The demo server is still starting. Please wait a few seconds and try again."
          : "Invalid credentials. Please check your Staff ID / Email and password.",
      );
    } finally {
      clearTimeout(slowTimer.current);
      setSlowServer(false);
      setLoading(false);
      setActiveDemo(null);
    }
  };

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    signIn(identifier, password);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-6">
      <Card className="w-full max-w-md shadow-elevated animate-fade-in">
        <CardHeader className="text-center">
          <div className="flex justify-center mb-4">
            <img
              src={eauLogo}
              alt="Ethiopian Aviation University"
              className="h-24 object-contain"
            />
          </div>
          <CardTitle className="font-display text-xl">
            EAU Attendance System
          </CardTitle>
          <CardDescription>Sign in to access your portal</CardDescription>
        </CardHeader>
        <CardContent>
          {/* One-click demo access */}
          <div className="rounded-lg border border-primary/30 bg-primary/5 p-4">
            <p className="text-sm font-semibold">Explore the live demo</p>
            <p className="text-xs text-muted-foreground mt-0.5">
              One click to sign in. Every account is filled with sample data.
            </p>
            <div className="grid grid-cols-2 gap-2 mt-3">
              {DEMO_ACCOUNTS.map((acc) => {
                const Icon = acc.icon;
                return (
                  <Button
                    key={acc.username}
                    type="button"
                    variant="outline"
                    disabled={loading}
                    onClick={() => signIn(acc.username, acc.password, acc.label)}
                    className="h-auto flex-col items-start gap-0.5 px-3 py-2 text-left bg-background"
                  >
                    <span className="flex items-center gap-1.5 text-sm font-medium">
                      <Icon className="h-4 w-4 text-primary" />
                      {activeDemo === acc.label ? "Signing in..." : acc.label}
                    </span>
                    <span className="text-[11px] font-normal text-muted-foreground">
                      {acc.description}
                    </span>
                  </Button>
                );
              })}
            </div>
            {slowServer && (
              <p className="text-xs text-muted-foreground mt-3">
                Waking up the demo server. The first sign-in can take up to a
                minute on free hosting.
              </p>
            )}
          </div>

          <div className="flex items-center gap-3 my-5">
            <div className="h-px flex-1 bg-border" />
            <span className="text-xs text-muted-foreground">
              or sign in manually
            </span>
            <div className="h-px flex-1 bg-border" />
          </div>

          <form onSubmit={handleLogin} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="identifier">Staff ID or Email</Label>
              <Input
                id="identifier"
                type="text"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="e.g. admin or teacher1"
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                required
              />
            </div>
            <Button type="submit" className="w-full" disabled={loading}>
              {loading && !activeDemo ? "Signing in..." : "Sign In"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
};

export default Login;
