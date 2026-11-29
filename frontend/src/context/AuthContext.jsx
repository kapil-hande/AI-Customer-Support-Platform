import { createContext, useContext, useEffect, useMemo, useState } from "react";
import api, { setAccessToken } from "../services/api.js";

const AuthContext = createContext(null);
let sessionRestoreRequest = null;

function restoreSession() {
  sessionRestoreRequest ||= api
    .post("/auth/session/")
    .then(async ({ data }) => {
      if (!data.authenticated) return { user: null, apiError: "" };
      setAccessToken(data.access);
      const currentUser = await api.get("/auth/me/");
      return { user: currentUser.data, apiError: "" };
    })
    .catch((error) => {
      setAccessToken(null);
      return {
        user: null,
        apiError:
          error.response?.status === 401
            ? ""
            : "The support API is unavailable. Check the backend and try again.",
      };
    })
    .finally(() => {
      sessionRestoreRequest = null;
    });

  return sessionRestoreRequest;
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [apiError, setApiError] = useState("");

  useEffect(() => {
    let active = true;

    restoreSession().then(({ user: restoredUser, apiError: restoreError }) => {
      if (!active) return;
      setUser(restoredUser);
      setApiError(restoreError);
      setLoading(false);
    });
    return () => {
      active = false;
    };
  }, []);

  async function login(credentials) {
    const { data } = await api.post("/auth/token/", credentials);
    setAccessToken(data.access);
    const currentUser = await api.get("/auth/me/");
    setUser(currentUser.data);
    setApiError("");
  }

  async function register(details) {
    await api.post("/auth/register/", details);
  }

  async function logout() {
    await api.post("/auth/logout/");
    setAccessToken(null);
    setUser(null);
  }

  const value = useMemo(
    () => ({ user, loading, apiError, login, register, logout }),
    [user, loading, apiError],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider.");
  }
  return context;
}
