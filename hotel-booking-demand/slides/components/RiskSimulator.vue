<template>
  <div class="sim">
    <div class="panel">
      <div class="row">
        <label class="lab">Hình thức cọc</label>
        <select v-model="deposit" class="sel">
          <option v-for="d in data.deposits" :key="d" :value="d">{{ d }}</option>
        </select>
      </div>

      <div class="row">
        <label class="lab">Số ngày đặt trước <b>{{ lead }}</b> ngày</label>
        <input v-model.number="lead" type="range" min="0" max="400" step="10" class="rng" />
      </div>

      <div class="row">
        <label class="lab">Yêu cầu đặc biệt <b>{{ req }}</b></label>
        <input v-model.number="req" type="range" min="0" max="5" step="1" class="rng" />
      </div>

      <p class="hint">{{ data.meta.scenario }}</p>
    </div>

    <div class="panel result">
      <div class="lab">Xác suất huỷ</div>
      <div class="prob" :style="{ color }">{{ pct }}</div>
      <div class="bar"><span :style="{ width: pct, background: color }"></span></div>
      <div class="verdict" :class="level">{{ verdict }}</div>
      <ul class="advice">
        <li v-for="(a, i) in advice" :key="i">{{ a }}</li>
      </ul>
      <p class="hint">Mô hình: RandomForestClassifier (F1 0,764 · ROC-AUC 0,909)</p>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import data from '../data/risk_grid.js'

const deposit = ref('No Deposit')
const lead = ref(220)
const req = ref(0)

const idx = computed(() => Math.min(data.leads.length - 1, Math.max(0, Math.round(lead.value / 10))))
const p = computed(() => data.grid[deposit.value][req.value][idx.value])
const pct = computed(() => `${(p.value * 100).toFixed(1)}%`)
const color = computed(() => (p.value >= 0.5 ? '#DC2626' : p.value >= 0.35 ? '#D97706' : '#059669'))
const level = computed(() => (p.value >= 0.5 ? 'high' : p.value >= 0.35 ? 'mid' : 'low'))
const verdict = computed(() =>
  p.value >= 0.5 ? '⚠️ NGUY CƠ HUỶ CAO — cần can thiệp'
  : p.value >= 0.35 ? '⚠️ Rủi ro trung bình — theo dõi sát'
  : '✅ Rủi ro thấp',
)

const advice = computed(() => {
  const out = []
  if (deposit.value === 'No Deposit' && lead.value > 60)
    out.push('Yêu cầu cọc 20–30% (đặt trước > 60 ngày nhưng chưa cọc).')
  if (lead.value > 120)
    out.push('Trên 120 ngày: cọc 50% hoặc thẻ đảm bảo.')
  if (req.value === 0)
    out.push('Chủ động hỏi nhu cầu — nhóm 0 yêu cầu đặc biệt huỷ tới 47,8%.')
  if (p.value >= 0.5)
    out.push('Đưa vào danh sách cảnh báo sớm: gọi xác nhận trước T-14 / T-7.')
  return out.slice(0, 3)
})
</script>

<style scoped>
.sim { display: grid; grid-template-columns: 1fr 1fr; gap: 1.1rem; align-items: start; }
.panel {
  background: #fafafa;
  border: 2px solid #e4e4e7;
  border-radius: 8px;
  padding: 1rem 1.1rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}
.row { margin-bottom: 0.85rem; }
.lab {
  display: block;
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-size: 0.68rem;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: #71717a;
  margin-bottom: 0.35rem;
}
.lab b { color: #09090b; font-size: 0.9rem; }
.sel {
  width: 100%;
  background: #ffffff;
  color: #09090b;
  border: 2px solid #e4e4e7;
  border-radius: 6px;
  padding: 0.45rem 0.6rem;
  font-family: inherit;
  font-size: 0.9rem;
}
.rng { width: 100%; accent-color: #0070f3; }
.hint { margin: 0.5rem 0 0; font-size: 0.66rem; color: #71717a; }
.result { text-align: left; }
.prob {
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-weight: 500;
  letter-spacing: -0.04em;
  font-size: 3.2rem;
  line-height: 1.05;
  color: #09090b;
}
.bar { height: 10px; border-radius: 99px; background: #f4f4f5; overflow: hidden; margin: 0.5rem 0 0.7rem; }
.bar span { display: block; height: 100%; border-radius: 99px; transition: width 0.35s ease, background 0.35s ease; }
.verdict { font-weight: 600; font-size: 0.92rem; margin-bottom: 0.5rem; }
.verdict.high { color: #b91c1c; }
.verdict.mid { color: #b45309; }
.verdict.low { color: #047857; }
.advice { margin: 0; padding: 0; list-style: none; }
.advice li {
  position: relative;
  padding-left: 1.1rem;
  font-size: 0.78rem;
  line-height: 1.4;
  color: #3f3f46;
  margin-bottom: 0.3rem;
}
.advice li::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0.5em;
  width: 6px;
  height: 6px;
  border-radius: 2px;
  background: #0070f3;
  transform: rotate(45deg);
}
</style>
