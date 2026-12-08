<script setup lang="ts">
defineProps<{
  title: string;
  message?: string;
}>();
</script>

<template>
  <div class="n37-empty text-center py-5 px-3">
    <p class="h5 mb-2">{{ title }}</p>
    <p v-if="message" class="text-body-secondary mb-3">{{ message }}</p>
    <slot />
  </div>
</template>