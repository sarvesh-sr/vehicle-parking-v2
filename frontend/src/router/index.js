import { createRouter, createWebHistory } from 'vue-router'
import Login from '../components/Login.vue'
import Register from '../components/Register.vue'
import AdminDashboard from '../components/AdminDashboard.vue'
import UserDashboard from '../components/UserDashboard.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'login',
      component: Login
    },
    {
      path: '/register',
      name: 'register',
      component: Register
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminDashboard,
      beforeEnter: (to, from, next) => {
        const token = localStorage.getItem('token');
        const role = localStorage.getItem('role');
        if (token && role === 'admin') {
          next();
        } else {
          next('/login');
        }
      }
    },
    {
      path: '/user',
      name: 'user',
      component: UserDashboard,
      beforeEnter: (to, from, next) => {
        const token = localStorage.getItem('token');
        const role = localStorage.getItem('role');
        if (token && role === 'user') {
          next();
        } else {
          next('/login');
        }
      }
    }
  ],
})

export default router
