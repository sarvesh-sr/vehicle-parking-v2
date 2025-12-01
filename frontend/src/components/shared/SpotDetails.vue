<script setup>
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import api from '../../services/api';

const router = useRouter();
const route = useRoute();
const spots = ref([]);

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchSpots = async () => {
  try {
    const lotId = route.params.id;
    const response = await api.get(`/parking-lots/${lotId}`);
    spots.value = response.data.parking_spots || [];
  } catch (error) {
    console.error('Failed to fetch spots');
  }
};

const getStatusText = (status) => {
  const statusMap = {
    0: 'Available',
    1: 'Reserved',
    2: 'Occupied'
  };
  return statusMap[status] || 'Unknown';
};

onMounted(() => {
  fetchSpots();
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
    
    <h1>Spot details</h1>
    
    <table>
      <thead>
        <tr>
          <th>Spot ID</th>
          <th>Spot Number</th>
          <th>Status</th>
          <th>Booked by (User Email)</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="spot in spots" :key="spot.id">
          <td>{{ spot.id }}</td>
          <td>{{ spot.spot_number }}</td>
          <td>{{ getStatusText(spot.status) }}</td>
          <td>{{ spot.booked_by || 'N/A' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
table {
  width: 100%;
  border-collapse: collapse;
  border: 3px solid black;
}

th, td {
  border: 1px solid black;
  padding: 8px;
  text-align: center;
}
</style>
