<template>
  <div class="card" :class="tone">
    <div class="num">
      <slot name="value">{{ value }}</slot>
    </div>
    <h4>{{ label }}</h4>
    <p v-if="hint">{{ hint }}</p>
  </div>
</template>

<script setup>
defineProps({
  value: { type: String, default: '' },
  label: { type: String, required: true },
  hint: { type: String, default: '' },
  tone: { type: String, default: '' }, // '', 'wine', 'green'
})
</script>
