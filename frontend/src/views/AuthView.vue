<template>
  <div class="auth-page">
    <div class="card">
      <h2>{{ mode === 'login' ? '登录' : '注册' }}</h2>
      <div class="form">
        <input v-model="username" placeholder="用户名" />
        <input v-model="password" placeholder="密码" type="password" />
        <button @click="submit">{{ mode === 'login' ? '登录' : '注册' }}</button>
      </div>
      <div class="switch">
        <span v-if="mode==='login'">还没有账号？</span>
        <span v-else>已有账号？</span>
        <a href="javascript:;" @click="toggle">{{ mode === 'login' ? '去注册' : '去登录' }}</a>
      </div>
      <p v-if="error" class="error">{{ error }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { register, login } from '../services/auth';
import { useRouter } from 'vue-router';

const router = useRouter();
const mode = ref<'login'|'register'>('login');
const username = ref('');
const password = ref('');
const error = ref('');

function toggle(){
  error.value = '';
  mode.value = mode.value === 'login' ? 'register' : 'login';
}

function submit(){
  try{
    error.value = '';
    if (mode.value === 'register'){
      register(username.value, password.value);
      alert('注册成功，请登录');
      mode.value = 'login';
      return;
    }
    login(username.value, password.value);
    router.push('/');
  } catch(e:any){
    error.value = e?.message || '失败';
  }
}
</script>

<style scoped>
.auth-page{display:flex;align-items:center;justify-content:center;min-height:60vh;padding:2rem}
.card{background:#fff;border:1px solid #eee;border-radius:10px;padding:2rem;max-width:360px;width:100%;box-shadow:0 10px 30px rgba(0,0,0,.06)}
h2{margin:0 0 1rem}
.form{display:flex;flex-direction:column;gap:.75rem}
input{padding:.65rem .75rem;border:1px solid #ddd;border-radius:8px}
button{padding:.65rem .75rem;border:0;border-radius:8px;background:#1a5fb4;color:#fff;font-weight:600;cursor:pointer}
.switch{margin-top:1rem;color:#666}
.switch a{margin-left:.25rem;color:#1a5fb4;text-decoration:none}
.error{color:#dc3545;margin-top:.75rem}
</style>


