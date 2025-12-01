<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';

const email = ref('');
const password = ref('');
const error = ref('');
const router = useRouter();

const handleLogin = async () => {
  try {
    const response = await apiClient.post('/login', {
      email: email.value,
      password: password.value
    });
    
    localStorage.setItem('token', response.data.access_token);
    localStorage.setItem('role', response.data.role);
    
    if (response.data.role === 'admin') {
      router.push('/admin');
    } else {
      router.push('/user');
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Login failed';
  }
};
</script>

<template>
  <div>
    <h2>Login</h2>
    <form @submit.prevent="handleLogin">
      <div>
        <label>Email:</label>
        <input type="email" v-model="email" required />
      </div>
      <div>
        <label>Password:</label>
        <input type="password" v-model="password" required />
      </div>
      <button type="submit">Login</button>
    </form>
    <p v-if="error">{{ error }}</p>
    <p>Don't have an account? <router-link to="/register">Register</router-link></p>
  </div>
</template>