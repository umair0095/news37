<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{
  page: number;
  totalPages: number;
}>();

const emit = defineEmits<{ change: [page: number] }>();

const items = computed<(number | null)[]>(() => {
  const wanted = new Set([1, props.totalPages, props.page - 1, props.page, props.page + 1]);
  const pages = [...wanted]
    .filter((page) => page >= 1 && page <= props.totalPages)
    .sort((a, b) => a - b);
  const result: (number | null)[] = [];
  pages.forEach((page, index) => {
    if (index > 0 && page - pages[index - 1] > 1) {
      result.push(null);
    }
    result.push(page);
  });
  return result;
});
</script>

<template>
  <nav v-if="totalPages > 1" aria-label="Pagination" class="pb-2">
    <ul class="pagination n37-pagination justify-content-center flex-wrap">
      <li class="page-item" :class="{ disabled: page <= 1 }">
        <button
          id="pagination-prev"
          class="page-link"
          type="button"
          :disabled="page <= 1"
          @click="emit('change', page - 1)"
        >
          Previous
        </button>
      </li>
      <li
        v-for="(item, index) in items"
        :key="item ?? `gap-${index}`"
        class="page-item"
        :class="{ active: item === page }"
      >
        <span v-if="item === null" class="page-link n37-page-gap" aria-hidden="true"
          >…</span
        >
        <button
          v-else
          class="page-link"
          type="button"
          :aria-label="`Page ${item}`"
          :aria-current="item === page ? 'page' : undefined"
          @click="emit('change', item)"
        >
          {{ item }}
        </button>
      </li>
      <li class="page-item" :class="{ disabled: page >= totalPages }">
        <button
          id="pagination-next"
          class="page-link"
          type="button"
          :disabled="page >= totalPages"
          @click="emit('change', page + 1)"
        >
          Next
        </button>
      </li>
    </ul>
  </nav>
</template>
