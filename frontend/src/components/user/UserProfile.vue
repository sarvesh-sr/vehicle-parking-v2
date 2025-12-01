<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';

const router = useRouter();
const user = ref({
  name: '',
  email: '',
  mobile: '',
  vehicle_number: ''
});
const password = ref('');
const confirmPassword = ref('');
const loading = ref(true);
const error = ref('');

const fetchProfile = async () => {
  try {
    const response = await apiClient.get('/profile');
    user.value = response.data;
  } catch (err) {
    error.value = 'Failed to load profile';
  } finally {
    loading.value = false;
  }
};

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const updateProfile = async () => {
  if (password.value && password.value !== confirmPassword.value) {
    alert('Passwords do not match');
    return;
  }
  
  try {
    const updateData = {
      name: user.value.name,
      mobile: user.value.mobile,
      vehicle_number: user.value.vehicle_number
    };
    
    if (password.value) {
      updateData.password = password.value;
    }
    
    await apiClient.put('/profile', updateData);
    alert('Profile updated successfully!');
    password.value = '';
    confirmPassword.value = '';
    await fetchProfile();
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to update profile');
  }
};

onMounted(() => {
  fetchProfile();
});
</script>

<template>
  <div>
    <nav>
      <router-link to="/user">Dashboard</router-link> | 
      <router-link to="/user/history">Parking History</router-link> | 
      <router-link to="/user/profile">Profile</router-link> | 
      <button @click="handleLogout">Logout</button>
    </nav>
    
    <h1>My Profile</h1>
    
    <div v-if="loading">Loading...</div>
    
    <div v-else>
      <form @submit.prevent="updateProfile">
        <div>
          <label>Name:</label><br>
          <input v-model="user.name" type="text" required />
        </div>
        
        <div>
          <label>Email:</label><br>
          <input v-model="user.email" type="email" disabled />
          <small>(Email cannot be changed)</small>
        </div>
        
        <div>
          <label>Mobile:</label><br>
          <input v-model="user.mobile" type="text" />
        </div>
        
        <div>
          <label>Vehicle Number:</label><br>
          <input v-model="user.vehicle_number" type="text" />
        </div>
        
        <hr>
        
        <h3>Change Password (Optional)</h3>
        
        <div>
          <label>New Password:</label><br>
          <input v-model="password" type="password" />
        </div>
        
        <div>
          <label>Confirm Password:</label><br>
          <input v-model="confirmPassword" type="password" />
        </div>
        
        <br>
        <button type="submit">Update Profile</button>
      </form>
      
      <p v-if="error" style="color: red;">{{ error }}</p>
    </div>
  </div>
</template>

<style scoped>
form {
  max-width: 500px;
  margin: 20px 0;
}

div {
  margin-bottom: 15px;
}

label {
  font-weight: bold;
}

input {
  width: 100%;
  padding: 8px;
  margin-top: 5px;
  box-sizing: border-box;
}

input:disabled {
  background-color: #f0f0f0;
  cursor: not-allowed;
}

button {
  padding: 10px 20px;
  cursor: pointer;
  background-color: #4CAF50;
  color: white;
  border: none;
}

button:hover {
  background-color: #45a049;
}

small {
  color: #666;
  font-size: 0.9em;
}

hr {
  margin: 30px 0;
}
</style>
