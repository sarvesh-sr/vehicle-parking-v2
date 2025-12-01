<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';

const name = ref('');
const email = ref('');
const mobile = ref('');
const vehicleNumber = ref('');
const password = ref('');
const error = ref('');
const success = ref('');
const router = useRouter();

const handleRegister = async () => {
  try {
    await apiClient.post('/register', {
      name: name.value,
      email: email.value,
      mobile: mobile.value,
      vehicle_number: vehicleNumber.value,
      password: password.value
    });
    
    const loginResponse = await apiClient.post('/login', {
      email: email.value,
      password: password.value
    });
    
    localStorage.setItem('token', loginResponse.data.access_token);
    localStorage.setItem('role', loginResponse.data.role);
    
    if (loginResponse.data.role === 'admin') {
      router.push('/admin');
    } else {
      router.push('/user');
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Registration failed';
  }
};
</script>

<template>
  <div>
    <h2>Register</h2>
    <form @submit.prevent="handleRegister">
      <div>
        <label>Name:</label>
        <input type="text" v-model="name" required />
      </div>
      <div>
        <label>Email:</label>
        <input type="email" v-model="email" required />
      </div>
      <div>
        <label>Mobile:</label>
        <input type="text" v-model="mobile" required />
      </div>
      <div>
        <label>Vehicle Number:</label>
        <input type="text" v-model="vehicleNumber" />
      </div>
      <div>
        <label>Password:</label>
        <input type="password" v-model="password" required />
      </div>
      <button type="submit">Register</button>
    </form>
    <p v-if="error">{{ error }}</p>
    <p v-if="success">{{ success }}</p>
    <p>Already have an account? <router-link to="/login">Login</router-link></p>
  </div>
</template>
