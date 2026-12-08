<script setup lang="ts">
import { ref } from "vue";

const model = defineModel<string>({ required: true });
const emit = defineEmits<{ submit: []; clear: [] }>();

const input = ref<HTMLInputElement | null>(null);

function clear(): void {
  model.value = "";
  emit("clear");
  input.value?.focus();
}
</script>

<template>
  <form role="search" class="n37-search-form" @submit.prevent="emit('submit')">
    <label class="n37-label d-block" for="search-input">Search Articles</label>
    <div class="d-flex n37-search">
      <div class="n37-search-field">
        <input
          id="search-input"
          ref="input"
          v-model="model"
          class="form-control"
          type="search"
          maxlength="200"
          autocomplete="off"
          placeholder="e.g. rail fares, energy bills"
          @keydown.esc="clear"
        />
        <button
          v-if="model"
          id="search-clear"
          class="n37-search-clear"
          type="button"
          aria-label="Clear search"
          @click="clear"
        >
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
      </div>
      <button id="search-submit" class="btn btn-primary" type="submit">
        Search
      </button>
    </div>
  </form>
</template>
