
<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';
import LineChart from '../charts/LineChart.vue';
import BarChart from '../charts/BarChart.vue';

const router = useRouter();
const user = ref(null);
const currentBooking = ref(null);
const parkingLots = ref([]);
const userStats = ref(null);
const loading = ref(true);
const error = ref('');
const showStats = ref(false);

const fetchUserProfile = async () => {
  try {
    const response = await apiClient.get('/profile');
    user.value = response.data;
  } catch (err) {
    error.value = 'Failed to load user details';
  }
};

const fetchUserStats = async () => {
  try {
    const response = await apiClient.get('/user/stats');
    userStats.value = response.data;
  } catch (err) {
    console.error('Failed to load user statistics:', err);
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
    await fetchUserStats(); // Refresh stats after release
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

const toggleStats = () => {
  showStats.value = !showStats.value;
};

// Chart data
const spendingTrendChartData = () => {
  if (!userStats.value) return null;
  
  return {
    labels: userStats.value.spending_trend.map(item => {
      const date = new Date(item.date);
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }),
    datasets: [{
      label: 'Daily Spending',
      data: userStats.value.spending_trend.map(item => item.amount),
      backgroundColor: 'rgba(59, 130, 246, 0.2)',
      borderColor: '#3b82f6',
      borderWidth: 2,
      fill: true,
      tension: 0.4
    }],
    isRevenue: true
  };
};

const monthlyBookingsChartData = () => {
  if (!userStats.value) return null;
  
  return {
    labels: userStats.value.monthly_bookings.map(item => item.month),
    datasets: [{
      label: 'Bookings',
      data: userStats.value.monthly_bookings.map(item => item.count),
      backgroundColor: '#10b981',
      borderWidth: 0
    }]
  };
};

onMounted(async () => {
  await fetchUserProfile();
  await fetchCurrentBooking();
  await fetchParkingLots();
  await fetchUserStats();
});
</script>

<template>
  <div class="user-dashboard">
    <nav class="navbar">
      <router-link to="/user">Dashboard</router-link> | 
      <router-link to="/user/history">Parking History</router-link> | 
      <router-link to="/user/profile">Profile</router-link> | 
      <button @click="handleLogout">Logout</button>
    </nav>
    
    <div class="dashboard-content">
      <h1>User Dashboard</h1>
      
      <div v-if="loading" class="loading">Loading...</div>
      
      <div v-else>
        <div v-if="user" class="user-info">
          <h2>Welcome, {{ user.name }}!</h2>
          <div class="info-cards">
            <div class="info-card">
              <span class="label">Email:</span>
              <span class="value">{{ user.email }}</span>
            </div>
            <div class="info-card">
              <span class="label">Mobile:</span>
              <span class="value">{{ user.mobile }}</span>
            </div>
            <div class="info-card">
              <span class="label">Vehicle:</span>
              <span class="value">{{ user.vehicle_number || 'Not provided' }}</span>
            </div>
          </div>
        </div>
        
        <!-- User Statistics Section -->
        <div v-if="userStats" class="stats-section">
          <div class="stats-header">
            <h2>My Statistics</h2>
            <button @click="toggleStats" class="toggle-btn">
              {{ showStats ? 'Hide Stats' : 'Show Stats' }}
            </button>
          </div>
          
          <div v-if="showStats" class="stats-content">
            <!-- Summary Cards -->
            <div class="stat-cards">
              <div class="stat-card">
                <h3>Total Bookings</h3>
                <p class="stat-value">{{ userStats.total_bookings }}</p>
              </div>
              
              <div class="stat-card">
                <h3>Total Spent</h3>
                <p class="stat-value">₹{{ userStats.total_spent.toFixed(2) }}</p>
              </div>
              
              <div class="stat-card">
                <h3>Favorite Lot</h3>
                <p class="stat-value-small">{{ userStats.most_visited_lot.name }}</p>
                <p class="stat-label">{{ userStats.most_visited_lot.visits }} visits</p>
              </div>
              
              <div class="stat-card">
                <h3>Avg Duration</h3>
                <p class="stat-value">{{ userStats.average_duration_hours }}h</p>
              </div>
            </div>

            <!-- Charts -->
            <div class="charts-row">
              <div class="chart-container">
                <h3>Spending Trend (Last 30 Days)</h3>
                <div class="chart-wrapper">
                  <LineChart v-if="spendingTrendChartData()" :data="spendingTrendChartData()" />
                </div>
              </div>

              <div class="chart-container">
                <h3>Monthly Bookings</h3>
                <div class="chart-wrapper">
                  <BarChart v-if="monthlyBookingsChartData()" :data="monthlyBookingsChartData()" />
                </div>
              </div>
            </div>
          </div>
        </div>

        <hr class="divider">
        
        <div v-if="currentBooking" class="current-booking">
          <h2>Current Booking</h2>
          <div class="booking-details">
            <div class="booking-info">
              <div class="info-row">
                <span class="label">Parking Lot:</span>
                <span class="value">{{ currentBooking.parking_lot_name }}</span>
              </div>
              <div class="info-row">
                <span class="label">Spot Number:</span>
                <span class="value">{{ currentBooking.spot_number }}</span>
              </div>
              <div class="info-row">
                <span class="label">Hourly Rate:</span>
                <span class="value">₹{{ currentBooking.hourly_rate }}</span>
              </div>
              <div class="info-row">
                <span class="label">Status:</span>
                <span class="value status" :class="'status-' + currentBooking.status">
                  {{ currentBooking.status_text }}
                </span>
              </div>
              <div class="info-row">
                <span class="label">Reserved At:</span>
                <span class="value">{{ formatToIST(currentBooking.reserved_at) }}</span>
              </div>
              <div v-if="currentBooking.occupied_at" class="info-row">
                <span class="label">Occupied At:</span>
                <span class="value">{{ formatToIST(currentBooking.occupied_at) }}</span>
              </div>
              <div v-if="currentBooking.duration_hours" class="info-row">
                <span class="label">Duration:</span>
                <span class="value">{{ currentBooking.duration_hours }} hours</span>
              </div>
              <div v-if="currentBooking.estimated_cost" class="info-row">
                <span class="label">Estimated Cost:</span>
                <span class="value cost">₹{{ currentBooking.estimated_cost.toFixed(2) }}</span>
              </div>
            </div>
            
            <div class="booking-actions">
              <button 
                v-if="currentBooking.status === 1" 
                @click="occupySpot" 
                class="btn-occupy">
                Occupy Spot
              </button>
              <button 
                v-if="currentBooking.status === 1 || currentBooking.status === 2" 
                @click="releaseSpot" 
                class="btn-release">
                {{ currentBooking.status === 1 ? 'Cancel Reservation' : 'Release Spot' }}
              </button>
            </div>
          </div>
        </div>
        
        <div v-else class="parking-lots">
          <h2>Available Parking Lots</h2>
          <div class="lots-table">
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
                  <td>₹{{ lot.hourly_rate }}</td>
                  <td>
                    <button 
                      @click="reserveSpot(lot.id)" 
                      :disabled="lot.capacity - lot.occupied === 0"
                      class="btn-reserve">
                      {{ lot.capacity - lot.occupied === 0 ? 'Full' : 'Reserve' }}
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        
        <p v-if="error" class="error-msg">{{ error }}</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.user-dashboard {
  padding: 20px;
  background-color: #f3f4f6;
  min-height: 100vh;
}

.navbar {
  background-color: #1f2937;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 30px;
}

.navbar a {
  color: white;
  text-decoration: none;
  margin: 0 10px;
  font-weight: 500;
}

.navbar a:hover {
  color: #60a5fa;
}

.navbar button {
  background-color: #ef4444;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  margin-left: 10px;
}

.navbar button:hover {
  background-color: #dc2626;
}

.dashboard-content {
  max-width: 1400px;
  margin: 0 auto;
}

.dashboard-content h1 {
  margin-bottom: 30px;
  color: #1f2937;
}

.loading {
  text-align: center;
  padding: 50px;
  font-size: 18px;
  color: #6b7280;
}

.user-info {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 30px;
}

.user-info h2 {
  margin: 0 0 20px 0;
  color: #1f2937;
}

.info-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 15px;
}

.info-card {
  background: #f9fafb;
  padding: 15px;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.info-card .label {
  color: #6b7280;
  font-size: 14px;
  font-weight: 500;
}

.info-card .value {
  color: #1f2937;
  font-size: 16px;
  font-weight: 600;
}

.stats-section {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 30px;
}

.stats-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.stats-header h2 {
  margin: 0;
  color: #1f2937;
}

.toggle-btn {
  background-color: #3b82f6;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
}

.toggle-btn:hover {
  background-color: #2563eb;
}

.stat-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  border-radius: 10px;
  text-align: center;
}

.stat-card h3 {
  margin: 0 0 10px 0;
  font-size: 14px;
  font-weight: 500;
  opacity: 0.9;
}

.stat-value {
  font-size: 36px;
  font-weight: bold;
  margin: 10px 0;
}

.stat-value-small {
  font-size: 20px;
  font-weight: bold;
  margin: 10px 0;
}

.stat-label {
  font-size: 13px;
  opacity: 0.8;
  margin: 5px 0 0 0;
}

.charts-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 25px;
}

.chart-container {
  background: #f9fafb;
  padding: 20px;
  border-radius: 10px;
}

.chart-container h3 {
  margin: 0 0 15px 0;
  color: #374151;
  font-size: 16px;
  font-weight: 600;
}

.chart-wrapper {
  height: 250px;
}

.divider {
  margin: 30px 0;
  border: none;
  border-top: 2px solid #e5e7eb;
}

.current-booking {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.current-booking h2 {
  margin: 0 0 20px 0;
  color: #1f2937;
}

.booking-details {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.booking-info {
  background: #f9fafb;
  padding: 20px;
  border-radius: 8px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #e5e7eb;
}

.info-row:last-child {
  border-bottom: none;
}

.info-row .label {
  color: #6b7280;
  font-weight: 500;
}

.info-row .value {
  color: #1f2937;
  font-weight: 600;
}

.info-row .value.status {
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 14px;
}

.status-1 {
  background-color: #fef3c7;
  color: #92400e;
}

.status-2 {
  background-color: #dbeafe;
  color: #1e40af;
}

.info-row .value.cost {
  color: #10b981;
  font-size: 18px;
}

.booking-actions {
  display: flex;
  gap: 15px;
}

.btn-occupy,
.btn-release,
.btn-reserve {
  padding: 12px 24px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  font-size: 15px;
  transition: all 0.2s;
}

.btn-occupy {
  background-color: #10b981;
  color: white;
  flex: 1;
}

.btn-occupy:hover {
  background-color: #059669;
}

.btn-release {
  background-color: #ef4444;
  color: white;
  flex: 1;
}

.btn-release:hover {
  background-color: #dc2626;
}

.btn-reserve {
  background-color: #3b82f6;
  color: white;
}

.btn-reserve:hover {
  background-color: #2563eb;
}

.btn-reserve:disabled {
  background-color: #9ca3af;
  cursor: not-allowed;
  opacity: 0.6;
}

.parking-lots {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.parking-lots h2 {
  margin: 0 0 20px 0;
  color: #1f2937;
}

.lots-table {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  border: 1px solid #e5e7eb;
}

th, td {
  border: 1px solid #e5e7eb;
  padding: 12px;
  text-align: center;
}

th {
  background-color: #f9fafb;
  color: #374151;
  font-weight: 600;
}

tbody tr:hover {
  background-color: #f9fafb;
}

.error-msg {
  background-color: #fee2e2;
  color: #991b1b;
  padding: 15px;
  border-radius: 8px;
  margin-top: 20px;
}
</style>
