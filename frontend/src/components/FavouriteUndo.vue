<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from "vue";

import { useFavouritesStore } from "../stores/favourites";

const UNDO_VISIBLE_MS = 8000;

const favourites = useFavouritesStore();
const failed = ref(false);
let timer: number | undefined;

function stopTimer(): void {
  window.clearTimeout(timer);
}

function startTimer(): void {
  stopTimer();
  timer = window.setTimeout(() => favourites.clearUndo(), UNDO_VISIBLE_MS);
}

async function undo(): Promise<void> {
  failed.value = false;
  try {
    await favourites.undoRemove();
  } catch {
    failed.value = true;
  }
}

watch(
  () => favourites.lastRemoved,
  (removed) => {
    failed.value = false;
    if (removed) {
      startTimer();
    } else {
      stopTimer();
    }
  },
);

onBeforeUnmount(stopTimer);
</script>

<template>
  <div class="n37-undo-region" aria-live="polite">
    <Transition name="n37-undo">
      <div
        v-if="favourites.lastRemoved"
        id="favourite-undo-bar"
        class="n37-undo"
        @mouseenter="stopTimer"
        @mouseleave="startTimer"
        @focusin="stopTimer"
        @focusout="startTimer"
      >
        <span class="n37-undo-text">
          {{ failed ? "Couldn't restore it. Try again?" : "Removed from favourites." }}
        </span>
        <button
          id="favourite-undo"
          type="button"
          class="n37-undo-btn"
          :disabled="favourites.isPending(favourites.lastRemoved.article.id)"
          @click="undo"
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M9 14L4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3" />
          </svg>
          Undo<span class="visually-hidden">
            removing “{{ favourites.lastRemoved.article.headline }}”</span
          >
        </button>
        <button
          id="favourite-undo-dismiss"
          type="button"
          class="n37-undo-close"
          aria-label="Dismiss"
          @click="favourites.clearUndo()"
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
      </div>
    </Transition>
  </div>
</template>
