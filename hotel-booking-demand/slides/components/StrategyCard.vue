<template>
  <div class="strategy">
    <div class="head">
      <span class="ico">{{ icon }}</span>
      <div>
        <h4>{{ title }}</h4>
        <span class="tag">{{ tag }}</span>
      </div>
    </div>
    <p class="body"><slot /></p>
    <div v-if="proof" class="proof">{{ proof }}</div>
  </div>
</template>

<script setup>
defineProps({
  icon: { type: String, default: '◆' },
  title: { type: String, required: true },
  tag: { type: String, default: '' },
  proof: { type: String, default: '' },
})
</script>

<style scoped>
.strategy {
  background: #fafafa;
  border: 2px solid #e4e4e7;
  border-left: 4px solid #0070f3;
  border-radius: 8px;
  padding: 0.85rem 0.95rem;
  height: 100%;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}
.head { display: flex; gap: 0.6rem; align-items: flex-start; }
.ico {
  font-size: 1.25rem;
  line-height: 1;
  background: #f4f4f5;
  border: 1px solid #e4e4e7;
  border-radius: 6px;
  padding: 0.3rem 0.45rem;
}
h4 {
  margin: 0;
  font-family: 'Inter', system-ui, sans-serif;
  color: #09090b;
  font-weight: 600;
  letter-spacing: -0.02em;
  font-size: 1rem;
}
.tag {
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-size: 0.6rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #71717a;
  font-weight: 500;
}
.body { margin: 0.5rem 0 0; font-size: 0.8rem; line-height: 1.45; color: #52525b; }
.proof {
  margin-top: 0.55rem;
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-size: 0.68rem;
  color: #0070f3;
  border-top: 1px dashed #d4d4d8;
  padding-top: 0.4rem;
}
</style>
