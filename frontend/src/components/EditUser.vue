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
    
    <h1>Edit User</h1>
    
    <form @submit.prevent="saveChanges">
      <div>
        <label for="name">Name:</label>
        <input type="text" id="name" v-model="user.name">
      </div>
      <div>
        <label for="email">Email:</label>
        <input type="text" id="email" v-model="user.email">
      </div>
      <div>
        <label for="mobile">Mobile:</label>
        <input type="text" id="mobile" v-model="user.mobile">
      </div>
      <div>
        <label for="vehicle_number">Vehicle_number:</label>
        <input type="text" id="vehicle_number" v-model="user.vehicle_number">
      </div>
      <button type="submit">Save Changes</button>
    </form>
    
    <form @submit.prevent="deleteUser">
      <button type="submit" style="color: red;">Delete User</button>
    </form>
  </div>
</template>

<script>
import api from '@/api';
import { useRouter, useRoute } from 'vue-router';

export default {
  setup() {
    const router = useRouter();
    const route = useRoute();
    
    const handleLogout = () => {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      router.push('/login');
    };
    
    return { router, route, handleLogout };
  },
  
  data() {
    return {
      user: {
        name: '',
        email: '',
        mobile: '',
        vehicle_number: ''
      }
    };
  },
  
  mounted() {
    this.fetchUser();
  },
  
  methods: {
    async fetchUser() {
      try {
        const userId = this.route.params.id;
        const response = await api.get(`/users/${userId}`);
        this.user = response.data;
      } catch (error) {
        console.error('Failed to fetch user');
      }
    },
    
    async saveChanges() {
      try {
        const userId = this.route.params.id;
        await api.put(`/users/${userId}`, this.user);
        alert('User updated successfully');
        this.router.push('/admin/users');
      } catch (error) {
        console.error('Failed to update user');
      }
    },
    
    async deleteUser() {
      if (confirm('Are you sure you want to delete this user?')) {
        try {
          const userId = this.route.params.id;
          await api.delete(`/users/${userId}`);
          this.router.push('/admin/users');
        } catch (error) {
          console.error('Failed to delete user');
        }
      }
    }
  }
};
</script>
