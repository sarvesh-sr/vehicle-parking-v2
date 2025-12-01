<template>
  <div>
    <nav>
      <router-link to="/admin">Dashboard</router-link> | 
      <router-link to="/admin/parking">Parking</router-link> | 
      <router-link to="/admin/users">Users</router-link> | 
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
          <th>Booked by (User ID)</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="spot in spots" :key="spot.spot_id">
          <td>{{ spot.id }}</td>
          <td>{{ spot.spot_number }}</td>
          <td>{{ spot.status == 1 ? 'Booked' : 'Available' }}</td>
          <td>{{ spot.booked_by || 'N/A' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import api from '@/api';
import { useRouter, useRoute } from 'vue-router';

export default {
  setup() {
    const router = useRouter();
    const route = useRoute();
    
    const handleLogout = () => {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      router.push('/login');
    };
    
    return { router, route, handleLogout };
  },
  
  data() {
    return {
      spots: []
    };
  },
  
  mounted() {
    this.fetchSpots();
  },
  
  methods: {
    async fetchSpots() {
      try {
        const lotId = this.route.params.id;
        const response = await api.get(`/parking-lots/${lotId}`);
        this.spots = response.data.parking_spots || [];
      } catch (error) {
        console.error('Failed to fetch spots');
      }
    }
  }
};
</script>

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
