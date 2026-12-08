import { defineStore } from "pinia";
import { computed, ref } from "vue";

import { apiFetch } from "../api";

export interface User {
    id: number;
    username: string;
    email: string;
    date_of_birth: string | null;
}

export interface SignupData {
    username: string;
    email: string;
    date_of_birth: string;
    password1: string;
    password2: string;
}

export type ProfileUpdate = Partial<Pick<User, "username" | "email" | "date_of_birth">>;

interface UserResponse {
    user: User | null;
}

export const useAuthStore = defineStore("auth", () => {
    const user = ref<User | null>(null);
    const loaded = ref(false);
    const isLoggedIn = computed(() => user.value !== null);

    async function fetchCurrentUser(): Promise<void> {
        try {
            const data = await apiFetch<UserResponse>("/auth/me/");
            user.value = data.user;
        } finally {
            loaded.value = true;
        }
    }

    async function login(username: string, password: string): Promise<void> {
        const data = await apiFetch<UserResponse>("/auth/login/", "POST", { username, password });
        user.value = data.user;
    }

    async function signup(payload: SignupData): Promise<void> {
        const data = await apiFetch<UserResponse>("/auth/signup/", "POST", payload);
        user.value = data.user;
    }

    async function logout(): Promise<void> {
        await apiFetch("/auth/logout/", "POST");
        user.value = null;
    }

    async function updateProfile(changes: ProfileUpdate): Promise<void> {
        const data = await apiFetch<UserResponse>("/auth/profile/", "PATCH", changes);
        user.value = data.user;
    }

    return { user, loaded, isLoggedIn, fetchCurrentUser, login, signup, logout, updateProfile };
});