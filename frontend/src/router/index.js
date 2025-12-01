import { createRouter, createWebHistory } from 'vue-router'
// Auth components
import Login from '../components/auth/Login.vue'
import Register from '../components/auth/Register.vue'
// Admin components
import AdminDashboard from '../components/admin/AdminDashboard.vue'
import ParkingManagement from '../components/admin/ParkingManagement.vue'
import UserManagement from '../components/admin/UserManagement.vue'
import AdminProfile from '../components/admin/AdminProfile.vue'
import EditUser from '../components/admin/EditUser.vue'
import EditParking from '../components/admin/EditParking.vue'
import AllBookings from '../components/admin/AllBookings.vue'
// User components
import UserDashboard from '../components/user/UserDashboard.vue'
import ParkingHistory from '../components/user/ParkingHistory.vue'
import UserProfile from '../components/user/UserProfile.vue'
// Shared components
import SpotDetails from '../components/shared/SpotDetails.vue'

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
      path: '/admin/parking',
      name: 'parking',
      component: ParkingManagement,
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
      path: '/admin/users',
      name: 'users',
      component: UserManagement,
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
      path: '/admin/profile',
      name: 'adminProfile',
      component: AdminProfile,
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
      path: '/admin/users/:id/edit',
      name: 'editUser',
      component: EditUser,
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
      path: '/admin/parking/:id/edit',
      name: 'editParking',
      component: EditParking,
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
      path: '/admin/parking/:id/spots',
      name: 'spotDetails',
      component: SpotDetails,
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
      path: '/admin/bookings',
      name: 'allBookings',
      component: AllBookings,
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
    },
    {
      path: '/user/history',
      name: 'parkingHistory',
      component: ParkingHistory,
      beforeEnter: (to, from, next) => {
        const token = localStorage.getItem('token');
        const role = localStorage.getItem('role');
        if (token && role === 'user') {
          next();
        } else {
          next('/login');
        }
      }
    },
    {
      path: '/user/profile',
      name: 'userProfile',
      component: UserProfile,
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
