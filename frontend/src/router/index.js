import { createRouter, createWebHistory } from 'vue-router'
import LandingView from '../views/LandingView.vue'
import UserView from '../views/UserView.vue'
import AdminView from '../views/AdminView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: LandingView,
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminView
    },

     {
      path: '/user',
      name: 'user',
      component: AdminView
    },
  ],
})

export default router
