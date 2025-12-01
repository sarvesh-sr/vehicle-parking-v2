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
    
    <h1>Parking Lot Management</h1>
    
    <div class="page">
      <div class="view-section">
        <h2>Available Parking Lots</h2>
        <table>
          <thead>
            <tr>
              <th>S.No.</th>
              <th>Lot Name</th>
              <th>Location</th>
              <th>PIN Code</th>
              <th>Maximum Spots</th>
              <th>Spots booked</th>
              <th>Spot details</th>
              <th>Hourly Rate</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(lot, index) in parkingLots" :key="lot.id">
              <td>{{ index + 1 }}</td>
              <td>{{ lot.name }}</td>
              <td>{{ lot.location }}</td>
              <td>{{ lot.pin_code }}</td>
              <td>{{ lot.capacity }}</td>
              <td>{{ lot.occupied }}</td>
              <td><router-link :to="`/admin/parking/${lot.id}/spots`">Click here</router-link></td>
              <td>&#8377; {{ lot.hourly_rate }}</td>
              <td class="actions">
                <router-link :to="`/admin/parking/${lot.id}/edit`">Edit</router-link>
                <button @click="deleteLot(lot.id)" class="dlt-button">Delete</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <div class="add-section">
        <h2>Add a new Parking Lot</h2>
        <form @submit.prevent="addParkingLot">
          <div class="field">
            <label for="name">Name:</label>
            <input type="text" id="name" v-model="newLot.name">
          </div>
          <div class="field">
            <label for="location">Location:</label>
            <input type="text" id="location" v-model="newLot.location">
          </div>
          <div class="field">
            <label for="pin_code">PIN Code:</label>
            <input type="text" id="pin_code" v-model="newLot.pin_code">
          </div>
          <div class="field">
            <label for="capacity">Maximum Spots:</label>
            <input type="number" id="capacity" v-model="newLot.capacity">
          </div>
          <div class="field">
            <label for="hourly_rate">Hourly Rate:</label>
            <input type="number" id="hourly_rate" v-model="newLot.hourly_rate">
          </div>
          <button type="submit">Add Parking Lot</button>
        </form>
      </div>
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
      parkingLots: [],
      newLot: {
        name: '',
        location: '',
        pin_code: '',
        capacity: '',
        hourly_rate: ''
      }
    };
  },
  
  mounted() {
    this.fetchParkingLots();
  },
  
  methods: {
    async fetchParkingLots() {
      try {
        const response = await api.get('/parking-lots');
        this.parkingLots = response.data;
      } catch (error) {
        console.error('Failed to fetch parking lots');
      }
    },
    
    async addParkingLot() {
      try {
        await api.post('/parking-lots', this.newLot);
        this.newLot = { name: '', location: '', pin_code: '', capacity: '', hourly_rate: '' };
        this.fetchParkingLots();
      } catch (error) {
        console.error('Failed to add parking lot');
      }
    },
    
    async deleteLot(id) {
      if (confirm('Are you sure you want to delete this parking lot?')) {
        try {
          await api.delete(`/parking-lots/${id}`);
          this.fetchParkingLots();
        } catch (error) {
          console.error('Failed to delete parking lot');
        }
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

.actions {
  display: flex;
  justify-content: space-evenly;
  align-items: center;
}

.dlt-button {
  color: red;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
}
</style>
