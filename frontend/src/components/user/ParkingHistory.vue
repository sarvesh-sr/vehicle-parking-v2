<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';

const router = useRouter();
const bookings = ref([]);
const loading = ref(true);

const fetchHistory = async () => {
  try {
    const response = await apiClient.get('/bookings/history');
    bookings.value = response.data;
  } catch (err) {
    console.error('Failed to fetch history');
  } finally {
    loading.value = false;
  }
};

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const formatToIST = (isoString) => {
  if (!isoString) return '-';
  const date = new Date(isoString);
  return date.toLocaleString('en-IN', {
    timeZone: 'Asia/Kolkata',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true
  });
};

onMounted(() => {
  fetchHistory();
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
    
    <h1>Parking History</h1>
    
    <div v-if="loading">Loading...</div>
    
    <div v-else>
      <table v-if="bookings.length > 0">
        <thead>
          <tr>
            <th>S.No.</th>
            <th>Parking Lot</th>
            <th>Spot Number</th>
            <th>Status</th>
            <th>Reserved At</th>
            <th>Occupied At</th>
            <th>Released At</th>
            <th>Duration (hrs)</th>
            <th>Cost (₹)</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(booking, index) in bookings" :key="booking.id">
            <td>{{ index + 1 }}</td>
            <td>{{ booking.parking_lot_name }}</td>
            <td>{{ booking.spot_number }}</td>
            <td>{{ booking.status_text }}</td>
            <td>{{ formatToIST(booking.reserved_at) }}</td>
            <td>{{ formatToIST(booking.occupied_at) }}</td>
            <td>{{ formatToIST(booking.released_at) }}</td>
            <td>{{ booking.duration_hours !== null && booking.duration_hours !== undefined ? booking.duration_hours : '-' }}</td>
            <td>{{ booking.cost ? '₹' + parseFloat(booking.cost).toFixed(2) : '-' }}</td>
          </tr>
        </tbody>
      </table>
      
      <p v-else>No parking history found.</p>
    </div>
  </div>
</template>

<style scoped>
table {
  width: 100%;
  border-collapse: collapse;
  border: 3px solid black;
  margin-top: 20px;
}

th, td {
  border: 1px solid black;
  padding: 8px;
  text-align: center;
}
</style>
