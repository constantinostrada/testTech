import { apiClient } from "./client";

export interface UserResponse {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
  updated_at: string;
}

export interface UserUpdate {
  full_name?: string;
  password?: string;
}

export const usersApi = {
  me(): Promise<UserResponse> {
    return apiClient.get<UserResponse>("/api/v1/users/me");
  },

  updateMe(data: UserUpdate): Promise<UserResponse> {
    return apiClient.patch<UserResponse>("/api/v1/users/me", data);
  },
};
