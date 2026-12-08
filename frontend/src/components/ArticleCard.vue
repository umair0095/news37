<script setup lang="ts">
import { computed, ref } from "vue";
import { RouterLink } from "vue-router";

import type { Article } from "../news";
import ArticleMeta from "./ArticleMeta.vue";
import FavouriteButton from "./FavouriteButton.vue";

const props = defineProps<{
  article: Article;
  index: number;
}>();

const imageFailed = ref(false);
const tint = computed(() => `var(--n37-img-${(props.index % 4) + 1})`);
</script>

<template>
  <article
    class="n37-card"
    :class="{ 'n37-card--noimg': !article.image_url }"
    :data-article-id="article.id"
  >
    <template v-if="article.image_url">
      <img
        v-if="!imageFailed"
        class="n37-card-img"
        :src="article.image_url"
        alt=""
        loading="lazy"
        referrerpolicy="no-referrer"
        :style="{ background: tint }"
        @error="imageFailed = true"
      />
      <div v-else class="n37-card-img" :style="{ background: tint }"></div>
    </template>
    <div class="n37-card-body">
      <h3 class="n37-card-title">
        <RouterLink :to="{ name: 'article', params: { id: article.id } }">{{
          article.headline
        }}</RouterLink>
      </h3>
      <ArticleMeta :article="article" />
      <p v-if="article.summary" class="n37-summary">{{ article.summary }}</p>
      <div class="n37-card-foot">
        <a
          class="n37-read"
          :href="article.url"
          target="_blank"
          rel="noopener noreferrer"
          >Read on {{ article.source
          }}<span class="visually-hidden"> (opens in a new tab)</span></a
        >
        <FavouriteButton :article="article" />
      </div>
    </div>
  </article>
</template>
