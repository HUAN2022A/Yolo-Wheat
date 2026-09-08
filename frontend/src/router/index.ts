import { createRouter, createWebHistory } from 'vue-router';
import HomeView from '../views/HomeView.vue';
import DetectionView from '../views/DetectionView.vue';
const HistoryView = () => import('../views/HistoryView.vue');
const AuthView = () => import('../views/AuthView.vue');
const AnnotationView = () => import('../views/AnnotationView.vue');
import { isAuthed } from '../services/auth';

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/detection',
      name: 'detection',
      component: DetectionView
    },
    {
      path: '/history',
      name: 'history',
      component: HistoryView
    },
    {
      path: '/annotation',
      name: 'annotation',
      component: AnnotationView
    },
    {
      path: '/auth',
      name: 'auth',
      component: AuthView
    }
  ]
});

export default router;

// 简易路由守卫：/detection 与 /history 需要登录
router.beforeEach((to, _from, next) => {
  const needAuth = ['/detection', '/history', '/annotation'];
  if (needAuth.includes(to.path) && !isAuthed()) {
    return next({ path: '/auth' });
  }
  next();
});
