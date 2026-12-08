import { ref } from "vue";

import { ApiError, type FieldErrors } from "../api";

export function useSubmit() {
    const errors = ref<FieldErrors>({});
    const submitting = ref(false);

    async function run(action: () => Promise<void>): Promise<boolean> {
        errors.value = {};
        submitting.value = true;
        try {
            await action();
            return true;
        } catch (error) {
            errors.value = error instanceof ApiError
                ? error.errors
                : { __all__: ["Something went wrong. Please try again."] };
            return false;
        } finally {
            submitting.value = false;
        }
    }

    return { errors, submitting, run };
}