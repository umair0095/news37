import { defineStore } from "pinia";
import { ref } from "vue";

import { apiFetch } from "../api";
import type { Category } from "../news";

export const useCategoriesStore = defineStore("categories", () => {
    const categories = ref<Category[]>([]);
    let request: Promise<void> | null = null;

    function load(): Promise<void> {
        request ??= apiFetch<{ categories: Category[] }>("/categories/")
            .then((data) => {
                categories.value = data.categories;
            })
            .catch((error: unknown) => {
                request = null;
                throw error;
            });
        return request;
    }

    return { categories, load };
});
