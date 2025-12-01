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
    
    <h1>Edit Parking Lot</h1>
    
    <form @submit.prevent="saveChanges">
      <div>
        <label for="name">Name:</label>
        <input type="text" id="name" v-model="parkingLot.name">
      </div>
      <div>
        <label for="location">Location:</label>
        <input type="text" id="location" v-model="parkingLot.location">
      </div>
      <div>
        <label for="pin_code">PIN Code:</label>
        <input type="text" id="pin_code" v-model="parkingLot.pin_code">
      </div>
      <div>
        <label for="capacity">Maximum Spots:</label>
        <input type="number" id="capacity" v-model="parkingLot.capacity">
      </div>
      <div>
        <label for="hourly_rate">Hourly Rate:</label>
        <input type="number" id="hourly_rate" v-model="parkingLot.hourly_rate">
      </div>
      <button type="submit">Save Changes</button>
    </form>
    
    <form @submit.prevent="deleteParkingLot">
      <button type="submit" style="color: red;">Delete Parking Lot</button>
    </form>
  </div>
</template>

<script>
import api from "../../services/api";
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
      parkingLot: {
        name: '',
        location: '',
        pin_code: '',
        capacity: '',
        hourly_rate: ''
      }
    };
  },
  
  mounted() {
    this.fetchParkingLot();
  },
  
  methods: {
    async fetchParkingLot() {
      try {
        const lotId = this.route.params.id;
        const response = await api.get(`/parking-lots/${lotId}`);
        this.parkingLot = response.data;
      } catch (error) {
        console.error('Failed to fetch parking lot');
      }
    },
    
    async saveChanges() {
      try {
        const lotId = this.route.params.id;
        await api.put(`/parking-lots/${lotId}`, this.parkingLot);
        alert('Parking lot updated successfully');
        this.router.push('/admin/parking');
      } catch (error) {
        console.error('Failed to update parking lot');
      }
    },
    
    async deleteParkingLot() {
      if (confirm('Are you sure you want to delete this parking lot?')) {
        try {
          const lotId = this.route.params.id;
          await api.delete(`/parking-lots/${lotId}`);
          this.router.push('/admin/parking');
        } catch (error) {
          console.error('Failed to delete parking lot');
        }
      }
    }
  }
};
</script>
