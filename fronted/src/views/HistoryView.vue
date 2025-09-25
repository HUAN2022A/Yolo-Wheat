<template>
  <div class="history-page">
    <h2>检测历史</h2>
    <div class="toolbar">
      <input v-model="q" placeholder="搜索文件名/exp" class="search" />
      <button class="refresh" @click="load" :disabled="loading">{{ loading ? '加载中...' : '刷新' }}</button>
    </div>

    <div v-if="loading" class="loading-history">
      <div class="loading-spinner"></div>
      <p>正在加载历史记录...</p>
    </div>

    <div v-else class="grid">
      <div v-for="item in filtered" :key="item.url" class="card">
        <img :src="BACKEND + item.url" class="thumb" />
        <div class="meta">
          <div class="name">{{ item.file }}</div>
          <div class="muted">exp: {{ item.exp || '-' }}</div>
          <div class="muted">{{ new Date(item.mtime * 1000).toLocaleString() }} · {{ (item.size/1024).toFixed(1) }} KB</div>
        </div>
        <div class="actions">
          <button @click="open(item)">详情</button>
          <a :href="BACKEND + item.url" target="_blank">原图</a>
        </div>
        <div v-if="opened === item.url" class="stages">
          <div class="stages-grid">
            <img v-for="(u,i) in item.stageImages || []" :key="i" :src="BACKEND + u" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
const BACKEND = 'http://localhost:5000';
const loading = ref(false);
const items = ref<any[]>([]);
const opened = ref<string>('');
const q = ref('');

const filtered = computed(()=>{
  if(!q.value.trim()) return items.value;
  const s = q.value.toLowerCase();
  return items.value.filter(it => (it.file||'').toLowerCase().includes(s) || (it.exp||'').toLowerCase().includes(s));
});

async function load(){
  loading.value = true;
  try{
    const res = await fetch(`${BACKEND}/api/scan_results`);
    const data = await res.json();
    items.value = data?.data?.items || [];
  } finally { loading.value = false; }
}

function open(it: any){
  opened.value = opened.value === it.url ? '' : it.url;
}

onMounted(load);
</script>

<style scoped>
.history-page{max-width:1200px;margin:0 auto;padding:2rem;}
.toolbar{display:flex;gap:.5rem;align-items:center;margin-bottom:1rem;}
.search{flex:1;max-width:420px;padding:.5rem .75rem;border:1px solid #ddd;border-radius:6px;}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.card{background:#fff;border:1px solid #eee;border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.thumb{width:100%;height:160px;object-fit:cover}
.meta{padding:.75rem}
.name{font-weight:600;margin-bottom:.25rem}
.muted{color:#666;font-size:.85rem}
.actions{display:flex;gap:.5rem;padding:.75rem}
.stages{padding:.5rem .75rem 1rem}
.stages-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(100px,1fr));gap:8px}
.stages-grid img{width:100%;height:84px;object-fit:cover;border-radius:6px}
.loading-history{display:flex;flex-direction:column;align-items:center;justify-content:center;padding:2rem}
.loading-spinner{width:40px;height:40px;border:4px solid #eee;border-top:4px solid #1a5fb4;border-radius:50%;animation:spin 1s linear infinite;margin-bottom:.5rem}
@keyframes spin{0%{transform:rotate(0)}100%{transform:rotate(360deg)}}
</style>

