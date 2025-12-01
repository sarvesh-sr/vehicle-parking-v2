<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '../../services/api';

const router = useRouter();
const admin = ref({
  name: '',
  email: '',
  mobile: '',
  vehicle_number: ''
});
const newPassword = ref('');

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchProfile = async () => {
  try {
    const response = await api.get('/profile');
    admin.value = response.data;
  } catch (error) {
    console.error('Failed to fetch profile');
  }
};

const updateProfile = async () => {
  try {
    const data = { ...admin.value };
    if (newPassword.value) {
      data.password = newPassword.value;
    }
    await api.put('/profile', data);
    alert('Profile updated successfully');
    newPassword.value = '';
  } catch (error) {
    console.error('Failed to update profile');
  }
};

onMounted(() => {
  fetchProfile();
});
</script>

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

<style scoped>
</style>
