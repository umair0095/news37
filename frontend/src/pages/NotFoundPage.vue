<script setup lang="ts">
import { RouterLink } from "vue-router";
</script>

<template>
  <section class="text-center py-5" aria-labelledby="not-found-heading">
    <p class="n37-kicker mb-2">Error 404</p>
    <h1 id="not-found-heading" class="display-6 mb-3">Page not found</h1>
    <p class="text-body-secondary mb-4">
      The page you were looking for doesn't exist or has moved.
    </p>
    <RouterLink class="btn btn-primary" :to="{ name: 'home' }">
      Back to the latest news
    </RouterLink>
  </section>
</template>