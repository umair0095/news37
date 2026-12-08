<script setup lang="ts">
import { ref, watch } from "vue";
import { RouterLink } from "vue-router";

import { ApiError } from "../api";
import ArticleMeta from "../components/ArticleMeta.vue";
import CommentSection from "../components/CommentSection.vue";
import EmptyState from "../components/EmptyState.vue";
import FavouriteButton from "../components/FavouriteButton.vue";
import LoadingState from "../components/LoadingState.vue";
import { fetchArticle, type Article } from "../news";
import { useFavouritesStore } from "../stores/favourites";

const props = defineProps<{ id: number }>();
const favourites = useFavouritesStore();

const article = ref<Article | null>(null);
const loading = ref(true);
const notFound = ref(false);
const error = ref("");
const imageFailed = ref(false);

async function load(): Promise<void> {
  loading.value = true;
  notFound.value = false;
  error.value = "";
  imageFailed.value = false;
  article.value = null;
  try {
    article.value = await fetchArticle(props.id);
    document.title = `${article.value.headline} | News37`;
  } catch (caught) {
    if (caught instanceof ApiError && caught.status === 404) {
      notFound.value = true;
    } else {
      error.value = "We couldn't load this article right now.";
    }
  } finally {
    loading.value = false;
  }
}

watch(() => props.id, load, { immediate: true });
favourites.load().catch(() => undefined);
</script>

<template>
  <LoadingState v-if="loading" label="Loading article…" />
  <EmptyState
    v-else-if="notFound"
    title="Article not found"
    message="It may have been removed from the news feed."
  >
    <RouterLink class="btn btn-primary" :to="{ name: 'home' }">
      Back to the latest news
    </RouterLink>
  </EmptyState>
  <div v-else-if="error" class="alert alert-danger d-flex align-items-center gap-3" role="alert">
    <span>{{ error }}</span>
    <button class="btn btn-outline-n37" type="button" @click="load">Try again</button>
  </div>
  <div v-else-if="article" class="row justify-content-center">
    <article class="col-lg-8" aria-labelledby="article-headline">
      <RouterLink id="article-back" class="btn btn-primary n37-action n37-action--back" :to="{ name: 'home' }">
        <svg class="n37-action-icon" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M19 12H5M11 6l-6 6 6 6" />
        </svg>
        Back to the latest news
      </RouterLink>
      <h1 id="article-headline" class="n37-article-title mt-3 mb-3">
        {{ article.headline }}
      </h1>
      <ArticleMeta :article="article" class="mb-4" />
      <img
        v-if="article.image_url && !imageFailed"
        class="n37-article-img mb-4"
        :src="article.image_url"
        alt=""
        referrerpolicy="no-referrer"
        @error="imageFailed = true"
      />
      <p v-if="article.summary" class="n37-article-summary">
        {{ article.summary }}
      </p>
      <div class="n37-article-actions">
        <a
          id="article-source-link"
          class="btn btn-primary n37-action n37-action--out"
          :href="article.url"
          target="_blank"
          rel="noopener noreferrer"
          >Read the full story on {{ article.source
          }}<span class="visually-hidden"> (opens in a new tab)</span
          ><svg class="n37-action-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" /></svg
        ></a>
        <FavouriteButton :article="article" />
      </div>
      <CommentSection :article-id="article.id" />
    </article>
  </div>
</template>
