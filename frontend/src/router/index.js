import { createRouter, createWebHistory } from 'vue-router'
import Login from '../components/Login.vue'
import Register from '../components/Register.vue'
import AdminDashboard from '../components/AdminDashboard.vue'
import UserDashboard from '../components/UserDashboard.vue'
import ParkingManagement from '../components/ParkingManagement.vue'
import UserManagement from '../components/UserManagement.vue'
import AdminProfile from '../components/AdminProfile.vue'
import EditUser from '../components/EditUser.vue'
import EditParking from '../components/EditParking.vue'
import SpotDetails from '../components/SpotDetails.vue'
import ParkingHistory from '../components/ParkingHistory.vue'
import AllBookings from '../components/AllBookings.vue'
import UserProfile from '../components/UserProfile.vue'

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
