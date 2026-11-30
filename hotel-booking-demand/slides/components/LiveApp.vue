<template>
  <div class="liveapp">
    <!-- App đang chạy -> nhúng app thật, chiếm trọn slide -->
    <iframe v-if="live" :src="url" title="Streamlit app" class="app" />
    <!-- Không kết nối được (VD: khi xuất PDF) -> hiện ảnh chụp -->
    <img v-else :src="fallback" alt="Ảnh chụp app" class="shot" />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'

const url = 'http://localhost:8501'
const fallback = '/charts/gui_full.png'
const live = ref(false)

onMounted(async () => {
  try {
    // mode: no-cors -> kết nối được thì resolve, không kết nối được thì throw
    await fetch(url, { mode: 'no-cors', cache: 'no-store' })
    live.value = true
  }
  catch {
    live.value = false
  }
})
</script>

<style scoped>
.liveapp {
  width: 100%;
  height: 100%;
  background: #fff;
  overflow: hidden;
}
.app {
  display: block;
  width: 125%;
  height: 125%;
  border: 0;
  transform: scale(0.8);
  transform-origin: 0 0;
}
.shot {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: top center;
}
</style>
