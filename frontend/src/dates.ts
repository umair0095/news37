export const MIN_AGE = 13;

export function latestBirthDate(): string {
    const date = new Date();
    date.setFullYear(date.getFullYear() - MIN_AGE);
    return date.toISOString().slice(0, 10);
}

const dateTimeFormat = new Intl.DateTimeFormat("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Europe/London",
});

export function formatDateTime(iso: string): string {
    return dateTimeFormat.format(new Date(iso));
}