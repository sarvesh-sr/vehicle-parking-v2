<script setup>
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import api from '../../services/api';

const router = useRouter();
const route = useRoute();
const user = ref({
  name: '',
  email: '',
  mobile: '',
  vehicle_number: ''
});

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchUser = async () => {
  try {
    const userId = route.params.id;
    const response = await api.get(`/users/${userId}`);
    user.value = response.data;
  } catch (error) {
    console.error('Failed to fetch user');
  }
};

const saveChanges = async () => {
  try {
    const userId = route.params.id;
    await api.put(`/users/${userId}`, user.value);
    alert('User updated successfully');
    router.push('/admin/users');
  } catch (error) {
    console.error('Failed to update user');
  }
};

const deleteUser = async () => {
  if (confirm('Are you sure you want to delete this user?')) {
    try {
      const userId = route.params.id;
      await api.delete(`/users/${userId}`);
      router.push('/admin/users');
    } catch (error) {
      console.error('Failed to delete user');
    }
  }
};

onMounted(() => {
  fetchUser();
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

<style scoped>
</style>
