<template>
  <div>
    <nav>
      <router-link to="/admin">Dashboard</router-link> | 
      <router-link to="/admin/parking">Parking</router-link> | 
      <router-link to="/admin/users">Users</router-link> | 
      <router-link to="/admin/bookings">Bookings</router-link> | 
      <router-link to="/admin/profile">Profile</router-link> | 
      <button @click="handleLogout">Logout</button>
    </nav>
    
    <h1>Edit Profile</h1>
    
    <form @submit.prevent="updateProfile">
      <div>
        <label for="name">Name:</label>
        <input type="text" id="name" v-model="admin.name">
      </div>
      <div>
        <label for="mobile">Mobile:</label>
        <input type="text" id="mobile" v-model="admin.mobile">
      </div>
      <div>
        <label for="vehicle-number">Vehicle Number:</label>
        <input type="text" id="vehicle-number" v-model="admin.vehicle_number">
      </div>
      <div>
        <label for="email">Email:</label>
        <input type="text" id="email" v-model="admin.email">
      </div>
      <div>
        <label for="new-password">New Password:</label>
        <input type="password" id="new-password" v-model="newPassword" placeholder="Enter new password">
      </div>
      <button type="submit">Update Profile</button>
    </form>
  </div>
</template>

<script>
import api from '@/api';
import { useRouter } from 'vue-router';

export default {
  setup() {
    const router = useRouter();
    
    const handleLogout = () => {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      router.push('/login');
    };
    
    return { router, handleLogout };
  },
  
  data() {
    return {
      admin: {
        name: '',
        email: '',
        mobile: '',
        vehicle_number: ''
      },
      newPassword: ''
    };
  },
  
  mounted() {
    this.fetchProfile();
  },
  
  methods: {
    async fetchProfile() {
      try {
        const response = await api.get('/profile');
        this.admin = response.data;
      } catch (error) {
        console.error('Failed to fetch profile');
      }
    },
    
    async updateProfile() {
      try {
        const data = { ...this.admin };
        if (this.newPassword) {
          data.password = this.newPassword;
        }
        await api.put('/profile', data);
        alert('Profile updated successfully');
        this.newPassword = '';
      } catch (error) {
        console.error('Failed to update profile');
      }
    }
  }
};
</script>
