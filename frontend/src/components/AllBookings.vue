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
            <td>{{ booking.duration_hours !== null && booking.duration_hours !== undefined ? booking.duration_hours : '-' }}</td>
            <td>{{ booking.cost ? '₹' + parseFloat(booking.cost).toFixed(2) : '-' }}</td>
          </tr>
        </tbody>
      </table>
      
      <p v-else>No bookings found.</p>
    </div>
  </div>
</template>

<script>
import api from '@/api';
import { useRouter } from 'vue-router';

export default {
  setup() {
    const router = useRouter();
    
    const handleLogout = () => {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      router.push('/login');
    };
    
    return { router, handleLogout };
  },
  
  data() {
    return {
      bookings: [],
      loading: true
    };
  },
  
  mounted() {
    this.fetchAllBookings();
  },
  
  methods: {
    async fetchAllBookings() {
      try {
        const response = await api.get('/bookings/all');
        this.bookings = response.data;
      } catch (error) {
        console.error('Failed to fetch bookings');
      } finally {
        this.loading = false;
      }
    },
    
    formatToIST(isoString) {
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
    }
  }
};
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
