<script setup lang="ts">
import type { Category } from "../news";

const model = defineModel<string>({ required: true });

defineProps<{ categories: Category[] }>();
</script>

<template>
  <fieldset class="border-0 p-0 m-0">
    <legend class="n37-label float-none fs-6 mb-2">Filter By Category</legend>
    <div class="n37-chips">
      <button
        id="category-all"
        class="n37-chip"
        type="button"
        :aria-pressed="model === ''"
        @click="model = ''"
      >
        All
      </button>
      <button
        v-for="category in categories"
        :id="`category-${category.slug}`"
        :key="category.slug"
        class="n37-chip"
        type="button"
        :aria-pressed="model === category.slug"
        @click="model = category.slug"
      >
        {{ category.name }}
      </button>
    </div>
  </fieldset>
</template>
