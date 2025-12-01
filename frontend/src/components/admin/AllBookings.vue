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
    
    <h1>All Bookings</h1>
    
    <div v-if="loading">Loading...</div>
    
    <div v-else>
      <table v-if="bookings.length > 0">
        <thead>
          <tr>
            <th>S.No.</th>
            <th>User Name</th>
            <th>User Email</th>
            <th>Parking Lot</th>
            <th>Spot Number</th>
            <th>Vehicle Number</th>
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
            <td>{{ booking.user_name }}</td>
            <td>{{ booking.user_email }}</td>
            <td>{{ booking.parking_lot_name }}</td>
            <td>{{ booking.spot_number }}</td>
            <td>{{ booking.vehicle_number }}</td>
            <td>{{ booking.status_text }}</td>
            <td>{{ formatToIST(booking.reserved_at) }}</td>
            <td>{{ formatToIST(booking.occupied_at) }}</td>
            <td>{{ formatToIST(booking.released_at) }}</td>
            <td>{{ booking.duration_hours ?? '-' }}</td>
            <td>{{ booking.cost ? '₹' + parseFloat(booking.cost).toFixed(2) : '-' }}</td>
          </tr>
        </tbody>
      </table>
      
      <p v-else>No bookings found.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from "../../services/api";

const router = useRouter();

const bookings = ref([]);
const loading = ref(true);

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

const fetchAllBookings = async () => {
  try {
    loading.value = true;
    const response = await api.get('/bookings/all');
    bookings.value = response.data;
  } catch (error) {
    console.error('Failed to fetch bookings', error);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchAllBookings();
});
</script>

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