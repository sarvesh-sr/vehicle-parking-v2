<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};
</script>

<template>
  <div>
    <h1>Admin Dashboard</h1>
    <p>Welcome, Admin!</p>
    <button @click="handleLogout">Logout</button>
  </div>
</template>