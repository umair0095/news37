<script setup lang="ts">
import { nextTick, ref } from "vue";
import { RouterView, useRouter } from "vue-router";

import AppFooter from "./components/AppFooter.vue";
import AppNavbar from "./components/AppNavbar.vue";

const router = useRouter();
const main = ref<HTMLElement | null>(null);

router.afterEach(async (to, from) => {
  if (from.matched.length === 0 || to.path === from.path) {
    return;
  }
  await nextTick();
  main.value?.focus();
});
</script>

<template>
  <div class="d-flex flex-column min-vh-100">
    <a class="visually-hidden-focusable n37-skip-link" href="#main-content"
      >Skip to main content</a
    >
    <AppNavbar />
    <main
      id="main-content"
      ref="main"
      class="container-lg py-4 py-md-5 flex-grow-1"
      tabindex="-1"
    >
      <RouterView />
    </main>
    <AppFooter />
  </div>
</template>