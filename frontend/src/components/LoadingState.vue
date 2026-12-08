<script setup lang="ts">
withDefaults(defineProps<{ label?: string }>(), { label: "Loading…" });
</script>

<template>
  <div
    class="d-flex justify-content-center align-items-center gap-2 py-5 text-body-secondary"
    role="status"
    aria-live="polite"
  >
    <span
      class="spinner-border spinner-border-sm text-primary"
      aria-hidden="true"
    ></span>
    <span>{{ label }}</span>
  </div>
</template>