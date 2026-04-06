"use client";

import { useEffect, useState } from "react";
import { usersApi, type UserResponse } from "@/lib/api/users";

interface UseUserResult {
  user: UserResponse | null;
  isLoading: boolean;
  error: Error | null;
  refetch: () => void;
}

export function useUser(): UseUserResult {
  const [user, setUser]       = useState<UserResponse | null>(null);
  const [isLoading, setLoading] = useState(true);
  const [error, setError]     = useState<Error | null>(null);
  const [tick, setTick]       = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    usersApi
      .me()
      .then((data) => { if (!cancelled) setUser(data); })
      .catch((err) => { if (!cancelled) setError(err); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [tick]);

  return { user, isLoading, error, refetch: () => setTick((t) => t + 1) };
}
