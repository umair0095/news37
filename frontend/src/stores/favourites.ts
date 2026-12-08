import { defineStore } from "pinia";
import { computed, ref, watch } from "vue";

import { apiFetch } from "../api";
import type { Article } from "../news";
import { useAuthStore } from "./auth";

export interface RemovedFavourite {
    article: Article;
    index: number;
}

export const useFavouritesStore = defineStore("favourites", () => {
    const auth = useAuthStore();
    const articles = ref<Article[]>([]);
    const loaded = ref(false);
    const pending = ref(new Set<number>());
    const lastRemoved = ref<RemovedFavourite | null>(null);
    const ids = computed(() => new Set(articles.value.map((article) => article.id)));
    let request: Promise<void> | null = null;

    function reset(): void {
        articles.value = [];
        loaded.value = false;
        lastRemoved.value = null;
        request = null;
    }

    function load(): Promise<void> {
        if (!auth.isLoggedIn) {
            return Promise.resolve();
        }
        request ??= apiFetch<{ favourites: Article[] }>("/favourites/")
            .then((data) => {
                articles.value = data.favourites;
                loaded.value = true;
            })
            .catch((error: unknown) => {
                request = null;
                throw error;
            });
        return request;
    }

    function isFavourite(id: number): boolean {
        return ids.value.has(id);
    }

    function isPending(id: number): boolean {
        return pending.value.has(id);
    }

    async function add(article: Article): Promise<void> {
        await apiFetch(`/favourites/${article.id}/`, "PUT");
        if (!isFavourite(article.id)) {
            articles.value = [article, ...articles.value];
        }
    }

    async function remove(id: number): Promise<void> {
        await apiFetch(`/favourites/${id}/`, "DELETE");
        const index = articles.value.findIndex((article) => article.id === id);
        if (index !== -1) {
            lastRemoved.value = { article: articles.value[index], index };
        }
        articles.value = articles.value.filter((article) => article.id !== id);
    }

    async function undoRemove(): Promise<void> {
        const removed = lastRemoved.value;
        if (removed === null || isPending(removed.article.id)) {
            return;
        }
        pending.value.add(removed.article.id);
        try {
            await apiFetch(`/favourites/${removed.article.id}/`, "PUT");
            lastRemoved.value = null;
            if (!isFavourite(removed.article.id)) {
                const next = [...articles.value];
                next.splice(Math.min(removed.index, next.length), 0, removed.article);
                articles.value = next;
            }
        } finally {
            pending.value.delete(removed.article.id);
        }
    }

    function clearUndo(): void {
        lastRemoved.value = null;
    }

    async function toggle(article: Article): Promise<void> {
        if (isPending(article.id)) {
            return;
        }
        pending.value.add(article.id);
        try {
            await (isFavourite(article.id) ? remove(article.id) : add(article));
        } finally {
            pending.value.delete(article.id);
        }
    }

    watch(
        () => auth.user?.id,
        () => reset(),
    );

    return {
        articles,
        loaded,
        lastRemoved,
        load,
        isFavourite,
        isPending,
        toggle,
        undoRemove,
        clearUndo,
    };
});
