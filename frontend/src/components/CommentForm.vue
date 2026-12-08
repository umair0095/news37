<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { COMMENT_MAX_LENGTH } from "../comments";
import { useSubmit } from "../composables/useSubmit";

const props = defineProps<{
  idPrefix: string;
  label: string;
  submitLabel: string;
  send: (body: string) => Promise<void>;
  autofocus?: boolean;
  cancellable?: boolean;
}>();

const emit = defineEmits<{ cancel: [] }>();

const { errors, submitting, run } = useSubmit();
const body = ref("");
const textarea = ref<HTMLTextAreaElement | null>(null);

const remaining = computed(() => COMMENT_MAX_LENGTH - body.value.length);
const fieldErrors = computed(() => [...(errors.value.body ?? []), ...(errors.value.parent_id ?? [])]);
const describedBy = computed(() =>
  [fieldErrors.value.length ? `${props.idPrefix}-error` : "", `${props.idPrefix}-count`]
    .filter(Boolean)
    .join(" "),
);

async function submit(): Promise<void> {
  if (await run(() => props.send(body.value.trim()))) {
    body.value = "";
  }
}

onMounted(() => {
  if (props.autofocus) {
    textarea.value?.focus();
  }
});
</script>

<template>
  <form :id="`${idPrefix}-form`" class="n37-comment-form" novalidate @submit.prevent="submit">
    <div v-if="errors.__all__" :id="`${idPrefix}-form-error`" class="alert alert-danger" role="alert">
      {{ errors.__all__.join(" ") }}
    </div>
    <label :for="`${idPrefix}-body`" class="form-label">{{ label }}</label>
    <textarea
      :id="`${idPrefix}-body`"
      ref="textarea"
      v-model="body"
      class="form-control"
      :class="{ 'is-invalid': fieldErrors.length }"
      rows="3"
      :maxlength="COMMENT_MAX_LENGTH"
      required
      :aria-invalid="fieldErrors.length ? 'true' : undefined"
      :aria-describedby="describedBy"
      @keydown.esc="cancellable && emit('cancel')"
    ></textarea>
    <div v-if="fieldErrors.length" :id="`${idPrefix}-error`" class="invalid-feedback">
      {{ fieldErrors.join(" ") }}
    </div>
    <div class="n37-comment-form-foot">
      <span :id="`${idPrefix}-count`" class="n37-comment-count">
        {{ remaining }} characters left
      </span>
      <div class="d-flex gap-2">
        <button
          v-if="cancellable"
          :id="`${idPrefix}-cancel`"
          type="button"
          class="btn btn-outline-n37"
          @click="emit('cancel')"
        >
          Cancel
        </button>
        <button
          :id="`${idPrefix}-submit`"
          type="submit"
          class="btn btn-primary"
          :disabled="submitting || body.trim().length === 0"
        >
          {{ submitting ? "Posting…" : submitLabel }}
        </button>
      </div>
    </div>
  </form>
</template>
