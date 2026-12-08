<script setup lang="ts">
import { formatDateTime } from "../dates";
import type { Article } from "../news";

defineProps<{ article: Article }>();
</script>

<template>
  <div class="n37-meta">
    <span class="n37-pill n37-pill--source">{{ article.source }}</span>
    <span class="n37-tag">{{ article.category.name }}</span>
    <time class="n37-pill n37-pill--date" :datetime="article.published_at">{{
      formatDateTime(article.published_at)
    }}</time>
  </div>
</template>
