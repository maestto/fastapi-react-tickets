import {
  createContext,
  useContext,
  useState,
  type ReactNode,
} from "react";

import { basicAuthHeader, checkAdmin } from "./api";

interface AuthState {
  username: string | null;
  authHeader: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthState | null>(null);

const STORAGE_KEY = "admin_auth";

interface Stored {
  username: string;
  authHeader: string;
}

function readStored(): Stored | null {
  const raw = sessionStorage.getItem(STORAGE_KEY);
  return raw ? (JSON.parse(raw) as Stored) : null;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [stored, setStored] = useState<Stored | null>(readStored);

  async function login(username: string, password: string): Promise<void> {
    const header = basicAuthHeader(username, password);
    // checkAdmin бросит исключение, если креды неверные, тогда вход не случится.
    const confirmed = await checkAdmin(header);
    const next = { username: confirmed, authHeader: header };
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    setStored(next);
  }

  function logout(): void {
    sessionStorage.removeItem(STORAGE_KEY);
    setStored(null);
  }

  return (
    <AuthContext.Provider
      value={{
        username: stored?.username ?? null,
        authHeader: stored?.authHeader ?? null,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth должен использоваться внутри AuthProvider");
  return ctx;
}
