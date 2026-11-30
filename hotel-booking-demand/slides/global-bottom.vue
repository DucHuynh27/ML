<template>
  <div v-if="show" class="deck-footer">
    <span class="brand">🏨 Hotel Booking Analytics · Nhóm 3</span>
    <span class="pager"><SlideCurrentNo /> / <SlidesTotal /></span>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useNav } from '@slidev/client'

const nav = useNav()
const show = computed(() => {
  const l = nav.currentLayout.value
  return l !== 'cover' && l !== 'end'
})
</script>

<style scoped>
.deck-footer {
  position: absolute;
  bottom: 12px;
  left: 0;
  right: 0;
  padding: 0 2.6rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-size: 0.6rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #a1a1aa;
  pointer-events: none;
}
.pager { font-weight: 500; color: #71717a; }
</style>
