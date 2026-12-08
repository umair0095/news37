<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute, useRouter } from "vue-router";

import type { Article } from "../news";
import { useAuthStore } from "../stores/auth";
import { useFavouritesStore } from "../stores/favourites";

const props = defineProps<{ article: Article }>();

const auth = useAuthStore();
const favourites = useFavouritesStore();
const route = useRoute();
const router = useRouter();
const failed = ref(false);

const saved = computed(() => favourites.isFavourite(props.article.id));
const label = computed(() =>
  saved.value
    ? `Remove “${props.article.headline}” from favourites`
    : `Save “${props.article.headline}” to favourites`,
);

async function toggle(): Promise<void> {
  if (!auth.isLoggedIn) {
    await router.push({ name: "login", query: { redirect: route.fullPath } });
    return;
  }
  failed.value = false;
  try {
    await favourites.toggle(props.article);
  } catch {
    failed.value = true;
  }
}
</script>

<template>
  <span class="n37-fav-wrap">
    <button
      :id="`favourite-${article.id}`"
      class="n37-heart"
      type="button"
      :aria-pressed="saved"
      :aria-label="label"
      :aria-busy="favourites.isPending(article.id)"
      :title="saved ? 'Remove from favourites' : 'Save to favourites'"
      @click="toggle"
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path
          d="M12 20s-7-4.35-9.2-8.6C1.3 8.4 3 5 6.4 5c2.1 0 3.6 1.2 4.6 2.7C12 6.2 13.5 5 15.6 5 19 5 20.7 8.4 19.2 11.4 17 15.65 12 20 12 20z"
        />
      </svg>
    </button>
    <span v-if="failed" class="n37-fav-error" role="alert">Couldn't update favourites.</span>
  </span>
</template>
