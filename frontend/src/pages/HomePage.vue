<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from "vue";
import { useRoute, useRouter, type LocationQueryRaw } from "vue-router";

import ArticleCard from "../components/ArticleCard.vue";
import CategoryFilter from "../components/CategoryFilter.vue";
import EmptyState from "../components/EmptyState.vue";
import LoadingState from "../components/LoadingState.vue";
import PaginationNav from "../components/PaginationNav.vue";
import SearchBar from "../components/SearchBar.vue";
import { fetchArticles, type ArticlePage } from "../news";
import { useCategoriesStore } from "../stores/categories";
import { useFavouritesStore } from "../stores/favourites";

interface Filters {
  q: string;
  category: string;
  page: number;
}

const LIVE_SEARCH_DELAY_MS = 350;

const route = useRoute();
const router = useRouter();
const categoriesStore = useCategoriesStore();
const favourites = useFavouritesStore();

function queryValue(key: string): string {
  const value = route.query[key];
  return typeof value === "string" ? value : "";
}

const q = computed(() => queryValue("q").trim());
const category = computed(() => queryValue("category"));
const page = computed(() => {
  const value = Number.parseInt(queryValue("page"), 10);
  return Number.isFinite(value) && value > 0 ? value : 1;
});

const searchText = ref(q.value);
const result = ref<ArticlePage | null>(null);
const loading = ref(false);
const error = ref("");
let latestRequest = 0;
let liveSearchTimer: number | undefined;

async function load(): Promise<void> {
  const requestId = ++latestRequest;
  loading.value = true;
  error.value = "";
  try {
    const data = await fetchArticles({ q: q.value, category: category.value, page: page.value });
    if (requestId === latestRequest) {
      result.value = data;
    }
  } catch {
    if (requestId === latestRequest) {
      error.value = "We couldn't load the news right now.";
    }
  } finally {
    if (requestId === latestRequest) {
      loading.value = false;
    }
  }
}

function navigate(changes: Partial<Filters>, replace = false): void {
  window.clearTimeout(liveSearchTimer);
  const next: Filters = { q: q.value, category: category.value, page: 1, ...changes };
  const query: LocationQueryRaw = {};
  if (next.q) {
    query.q = next.q;
  }
  if (next.category) {
    query.category = next.category;
  }
  if (next.page > 1) {
    query.page = String(next.page);
  }
  const location = { name: "home", query };
  void (replace ? router.replace(location) : router.push(location));
}

function search(): void {
  navigate({ q: searchText.value.trim() });
}

function clearSearch(): void {
  navigate({ q: "" });
}

const selectedCategory = computed({
  get: () => category.value,
  set: (slug: string) => navigate({ category: slug }),
});

const summary = computed(() => {
  if (!result.value) {
    return "";
  }
  const count = result.value.count;
  const noun = count === 1 ? "Article" : "Articles";
  return q.value ? `${count} ${noun} Found For “${q.value}”` : `${count} ${noun}`;
});

watch(q, (value) => {
  if (value !== searchText.value.trim()) {
    searchText.value = value;
  }
});
watch(searchText, (value) => {
  window.clearTimeout(liveSearchTimer);
  const text = value.trim();
  if (text === q.value) {
    return;
  }
  liveSearchTimer = window.setTimeout(() => navigate({ q: text }, true), LIVE_SEARCH_DELAY_MS);
});
watch([q, category, page], load, { immediate: true });
onBeforeUnmount(() => window.clearTimeout(liveSearchTimer));
categoriesStore.load().catch(() => undefined);
favourites.load().catch(() => undefined);
</script>

<template>
  <header class="n37-hero text-center pb-3">
    <h1>Latest News</h1>
    <p class="n37-sub">Headlines from across the UK, updated daily</p>
  </header>

  <section
    class="n37-filters d-flex flex-column align-items-center gap-4 pb-2"
    aria-label="Search and filter"
  >
    <SearchBar v-model="searchText" @submit="search" @clear="clearSearch" />
    <CategoryFilter v-model="selectedCategory" :categories="categoriesStore.categories" />
  </section>

  <section class="py-4" aria-labelledby="results-heading">
    <h2 id="results-heading" class="visually-hidden">Articles</h2>
    <p id="results-summary" class="text-body-secondary text-center mb-3" role="status">
      {{ loading ? "Loading…" : summary }}
    </p>
    <div v-if="error" class="alert alert-danger d-flex align-items-center gap-3" role="alert">
      <span>{{ error }}</span>
      <button class="btn btn-outline-n37" type="button" @click="load">Try again</button>
    </div>
    <LoadingState v-else-if="loading && !result" label="Loading articles…" />
    <EmptyState
      v-else-if="result && result.count === 0"
      title="No articles found"
      message="Try a different search or category."
    >
      <button
        id="clear-filters"
        class="btn btn-outline-n37"
        type="button"
        @click="navigate({ q: '', category: '' })"
      >
        Show all articles
      </button>
    </EmptyState>
    <div
      v-else-if="result"
      id="article-grid"
      class="row row-cols-1 row-cols-md-2 row-cols-lg-3 g-4"
      :aria-busy="loading"
    >
      <div v-for="(article, index) in result.results" :key="article.id" class="col">
        <ArticleCard :article="article" :index="index" />
      </div>
    </div>
  </section>

  <PaginationNav
    v-if="result && !error"
    :page="result.page"
    :total-pages="result.total_pages"
    @change="(target) => navigate({ page: target })"
  />
</template>
