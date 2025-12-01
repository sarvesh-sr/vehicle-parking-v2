
<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../api';

const router = useRouter();
const user = ref(null);
const loading = ref(true);
const error = ref('');

const fetchUserProfile = async () => {
  try {
    const response = await apiClient.get('/profile');
    user.value = response.data;
  } catch (err) {
    error.value = 'Failed to load user details';
  } finally {
    loading.value = false;
  }
};

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

onMounted(() => {
  fetchUserProfile();
});
</script>


<template>
  <div>
    <h1>User Dashboard</h1>
    <div v-if="loading">Loading...</div>
    <div v-else-if="user">
      <h2>Welcome, {{ user.name }}!</h2>
      <p><strong>Name:</strong> {{ user.name }}</p>
      <p><strong>Email:</strong> {{ user.email }}</p>
      <p><strong>Mobile:</strong> {{ user.mobile }}</p>
      <p><strong>Vehicle Number:</strong> {{ user.vehicle_number || 'Not provided' }}</p>
    </div>
    <p v-else-if="error">{{ error }}</p>
    <button @click="handleLogout">Logout</button>
  </div>
</template>
