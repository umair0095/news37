export type FieldErrors = Record<string, string[]>;

export class ApiError extends Error {
    status: number;
    errors: FieldErrors;

    constructor(status: number, errors: FieldErrors) {
        super(Object.values(errors).flat()[0] ?? `Request failed (${status})`);
        this.status = status;
        this.errors = errors;
    }
}

type Method = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

function getCookie(name: string): string | null {
    const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
    return match ? decodeURIComponent(match[1]) : null;
}

let csrfRequest: Promise<void> | null = null;

async function ensureCsrfCookie(): Promise<void> {
    if (getCookie("csrftoken")) {
        return;
    }
    csrfRequest ??= fetch("/api/auth/csrf/", { credentials: "same-origin" }).then(() => undefined);
    await csrfRequest;
}

export async function apiFetch<T>(path: string, method: Method = "GET", body?: unknown): Promise<T> {
    const headers: Record<string, string> = { Accept: "application/json" };
    if (method !== "GET") {
        await ensureCsrfCookie();
        headers["X-CSRFToken"] = getCookie("csrftoken") ?? "";
    }
    if (body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(`/api${path}`, {
        method,
        headers,
        credentials: "same-origin",
        body: body === undefined ? undefined : JSON.stringify(body),
    });
    const data = await response.json().catch(() => null);

    if (!response.ok) {
        throw new ApiError(response.status, data?.errors ?? { __all__: [`Request failed (${response.status})`] });
    }
    return data as T;
}