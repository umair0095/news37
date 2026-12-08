<script setup lang="ts">
defineOptions({ inheritAttrs: false });

const model = defineModel<string>({ required: true });

defineProps<{
  id: string;
  label: string;
  errors?: string[];
}>();
</script>

<template>
  <div class="mb-3">
    <label :for="id" class="form-label">{{ label }}</label>
    <input
      :id="id"
      v-model="model"
      v-bind="$attrs"
      class="form-control"
      :class="{ 'is-invalid': errors?.length }"
      :aria-invalid="errors?.length ? 'true' : undefined"
      :aria-describedby="errors?.length ? `${id}-error` : undefined"
    />
    <div v-if="errors?.length" :id="`${id}-error`" class="invalid-feedback">
      {{ errors.join(" ") }}
    </div>
  </div>
</template>
