
<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../api';

const router = useRouter();
const user = ref(null);
const currentBooking = ref(null);
const parkingLots = ref([]);
const loading = ref(true);
const error = ref('');

const fetchUserProfile = async () => {
  try {
    const response = await apiClient.get('/profile');
    user.value = response.data;
  } catch (err) {
    error.value = 'Failed to load user details';
  }
};

const fetchCurrentBooking = async () => {
  try {
    const response = await apiClient.get('/bookings/current');
    if (response.status === 204 || !response.data) {
      currentBooking.value = null;
    } else {
      currentBooking.value = response.data;
    }
  } catch (err) {
    if (err.response && err.response.status === 204) {
      currentBooking.value = null;
    } else {
      console.error('Error fetching current booking:', err);
      currentBooking.value = null;
    }
  }
};

const fetchParkingLots = async () => {
  try {
    const response = await apiClient.get('/parking-lots');
    parkingLots.value = response.data;
  } catch (err) {
    error.value = 'Failed to load parking lots';
  } finally {
    loading.value = false;
  }
};

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const reserveSpot = async (lotId) => {
  try {
    await apiClient.post('/bookings/reserve', { lot_id: lotId });
    alert('Spot reserved successfully!');
    await fetchCurrentBooking();
    await fetchParkingLots();
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to reserve spot');
  }
};

const occupySpot = async () => {
  if (!currentBooking.value || !currentBooking.value.id) {
    alert('No active booking found');
    return;
  }
  
  try {
    await apiClient.post(`/bookings/${currentBooking.value.id}/occupy`);
    alert('Spot occupied successfully!');
    await fetchCurrentBooking();
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to occupy spot');
  }
};

const releaseSpot = async () => {
  if (!currentBooking.value || !currentBooking.value.id) {
    alert('No active booking found');
    return;
  }
  
  try {
    const response = await apiClient.post(`/bookings/${currentBooking.value.id}/release`);
    const { duration_hours, total_cost, hourly_rate } = response.data;
    
    let message = 'Spot released successfully!';
    if (duration_hours && total_cost) {
      message += `\n\nParking Summary:\nDuration: ${duration_hours} hours\nRate: ₹${hourly_rate}/hour\nTotal Cost: ₹${total_cost.toFixed(2)}`;
    }
    
    alert(message);
    currentBooking.value = null;
    await fetchParkingLots();
  } catch (err) {
    alert(err.response?.data?.message || 'Failed to release spot');
  }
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

onMounted(async () => {
  await fetchUserProfile();
  await fetchCurrentBooking();
  await fetchParkingLots();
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
    
    <h1>User Dashboard</h1>
    
    <div v-if="loading">Loading...</div>
    
    <div v-else>
      <div v-if="user">
        <h2>Welcome, {{ user.name }}!</h2>
        <p><strong>Email:</strong> {{ user.email }}</p>
        <p><strong>Mobile:</strong> {{ user.mobile }}</p>
        <p><strong>Vehicle Number:</strong> {{ user.vehicle_number || 'Not provided' }}</p>
      </div>
      
      <hr>
      
      <div v-if="currentBooking">
        <h2>Current Booking</h2>
        <p><strong>Parking Lot:</strong> {{ currentBooking.parking_lot_name }}</p>
        <p><strong>Spot Number:</strong> {{ currentBooking.spot_number }}</p>
        <p><strong>Hourly Rate:</strong> ₹{{ currentBooking.hourly_rate }}</p>
        <p><strong>Status:</strong> {{ currentBooking.status_text }}</p>
        <p><strong>Reserved At:</strong> {{ formatToIST(currentBooking.reserved_at) }}</p>
        <p v-if="currentBooking.occupied_at"><strong>Occupied At:</strong> {{ formatToIST(currentBooking.occupied_at) }}</p>
        <p v-if="currentBooking.duration_hours"><strong>Duration:</strong> {{ currentBooking.duration_hours }} hours</p>
        <p v-if="currentBooking.estimated_cost"><strong>Estimated Cost:</strong> ₹{{ currentBooking.estimated_cost.toFixed(2) }}</p>
        
        <div style="margin-top: 15px;">
          <button v-if="currentBooking.status === 1" @click="occupySpot" style="margin-right: 10px;">Occupy Spot</button>
          <button v-if="currentBooking.status === 1 || currentBooking.status === 2" @click="releaseSpot" style="background-color: #f44336; color: white;">
            {{ currentBooking.status === 1 ? 'Cancel Reservation' : 'Release Spot' }}
          </button>
        </div>
      </div>
      
      <div v-else>
        <h2>Available Parking Lots</h2>
        <table>
          <thead>
            <tr>
              <th>Lot Name</th>
              <th>Location</th>
              <th>PIN Code</th>
              <th>Available Spots</th>
              <th>Hourly Rate</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="lot in parkingLots" :key="lot.id">
              <td>{{ lot.name }}</td>
              <td>{{ lot.location }}</td>
              <td>{{ lot.pin_code }}</td>
              <td>{{ lot.capacity - lot.occupied }}</td>
              <td>&#8377; {{ lot.hourly_rate }}</td>
              <td>
                <button 
                  @click="reserveSpot(lot.id)" 
                  :disabled="lot.capacity - lot.occupied === 0">
                  {{ lot.capacity - lot.occupied === 0 ? 'Full' : 'Reserve' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <p v-if="error">{{ error }}</p>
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

button {
  padding: 5px 10px;
  cursor: pointer;
}

button:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

hr {
  margin: 20px 0;
}
</style>
