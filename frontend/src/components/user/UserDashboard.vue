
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
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
      <div class="container-fluid">
        <a class="navbar-brand" href="#">
          <i class="bi bi-car-front-fill me-2"></i>Parking App
        </a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav ms-auto">
            <li class="nav-item">
              <router-link to="/user" class="nav-link active">
                <i class="bi bi-speedometer2 me-1"></i>Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/user/history" class="nav-link">
                <i class="bi bi-clock-history me-1"></i>History
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/user/profile" class="nav-link">
                <i class="bi bi-person-fill me-1"></i>Profile
              </router-link>
            </li>
            <li class="nav-item">
              <button class="btn btn-outline-danger ms-lg-2" @click="handleLogout">
                <i class="bi bi-box-arrow-right me-1"></i>Logout
              </button>
            </li>
          </ul>
        </div>
      </div>
    </nav>
    
    <div class="container-fluid px-3 px-lg-4">
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
      </div>
      
      <div v-else>
        <!-- User Welcome Card -->
        <div v-if="user" class="card shadow-sm mb-4">
          <div class="card-body">
            <h2 class="mb-3">
              <i class="bi bi-person-circle me-2 text-primary"></i>
              Welcome, {{ user.name }}!
            </h2>
            <div class="row g-3">
              <div class="col-md-4">
                <div class="info-badge">
                  <i class="bi bi-envelope-fill text-primary me-2"></i>
                  <span class="fw-bold">Email:</span>
                  <span class="ms-2">{{ user.email }}</span>
                </div>
              </div>
              <div class="col-md-4">
                <div class="info-badge">
                  <i class="bi bi-phone-fill text-success me-2"></i>
                  <span class="fw-bold">Mobile:</span>
                  <span class="ms-2">{{ user.mobile || 'Not provided' }}</span>
                </div>
              </div>
              <div class="col-md-4">
                <div class="info-badge">
                  <i class="bi bi-car-front-fill text-info me-2"></i>
                  <span class="fw-bold">Vehicle:</span>
                  <span class="ms-2">{{ user.vehicle_number || 'Not provided' }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- User Statistics Section -->
        <div v-if="userStats" class="card shadow-sm mb-4">
          <div class="card-header bg-gradient d-flex justify-content-between align-items-center">
            <h4 class="mb-0"><i class="bi bi-bar-chart-fill me-2"></i>My Statistics</h4>
            <button @click="toggleStats" class="btn btn-sm btn-outline-light">
              <i :class="showStats ? 'bi bi-eye-slash' : 'bi bi-eye'" class="me-1"></i>
              {{ showStats ? 'Hide' : 'Show' }}
            </button>
          </div>
          
          <div v-if="showStats" class="card-body">
            <!-- Summary Cards -->
            <div class="row g-3 mb-4">
              <div class="col-6 col-lg-3">
                <div class="stat-card gradient-purple">
                  <i class="bi bi-calendar-check stat-icon"></i>
                  <h6>Total Bookings</h6>
                  <h3 class="mb-0">{{ userStats.total_bookings }}</h3>
                </div>
              </div>
              
              <div class="col-6 col-lg-3">
                <div class="stat-card gradient-green">
                  <i class="bi bi-currency-rupee stat-icon"></i>
                  <h6>Total Spent</h6>
                  <h3 class="mb-0">₹{{ userStats.total_spent.toFixed(2) }}</h3>
                </div>
              </div>
              
              <div class="col-6 col-lg-3">
                <div class="stat-card gradient-blue">
                  <i class="bi bi-geo-alt-fill stat-icon"></i>
                  <h6>Favorite Lot</h6>
                  <p class="mb-0 small fw-bold">{{ userStats.most_visited_lot.name }}</p>
                  <small>{{ userStats.most_visited_lot.visits }} visits</small>
                </div>
              </div>
              
              <div class="col-6 col-lg-3">
                <div class="stat-card gradient-orange">
                  <i class="bi bi-clock-fill stat-icon"></i>
                  <h6>Avg Duration</h6>
                  <h3 class="mb-0">{{ userStats.average_duration_hours }}h</h3>
                </div>
              </div>
            </div>

            <!-- Charts -->
            <div class="row g-4">
              <div class="col-lg-6">
                <div class="chart-card">
                  <h5 class="mb-3"><i class="bi bi-graph-up me-2"></i>Spending Trend (Last 30 Days)</h5>
                  <div class="chart-wrapper">
                    <LineChart v-if="spendingTrendChartData()" :data="spendingTrendChartData()" />
                  </div>
                </div>
              </div>

              <div class="col-lg-6">
                <div class="chart-card">
                  <h5 class="mb-3"><i class="bi bi-bar-chart-line me-2"></i>Monthly Bookings</h5>
                  <div class="chart-wrapper">
                    <BarChart v-if="monthlyBookingsChartData()" :data="monthlyBookingsChartData()" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Current Booking Card -->
        <div v-if="currentBooking" class="card shadow-sm mb-4 border-primary">
          <div class="card-header bg-primary text-white">
            <h4 class="mb-0"><i class="bi bi-bookmark-fill me-2"></i>Current Booking</h4>
          </div>
          <div class="card-body">
            <div class="row g-3">
              <div class="col-md-6">
                <div class="booking-detail">
                  <i class="bi bi-building text-primary me-2"></i>
                  <strong>Parking Lot:</strong> {{ currentBooking.parking_lot_name }}
                </div>
              </div>
              <div class="col-md-6">
                <div class="booking-detail">
                  <i class="bi bi-pin-map-fill text-success me-2"></i>
                  <strong>Spot Number:</strong> 
                  <span class="badge bg-dark ms-2">{{ currentBooking.spot_number }}</span>
                </div>
              </div>
              <div class="col-md-6">
                <div class="booking-detail">
                  <i class="bi bi-cash text-warning me-2"></i>
                  <strong>Hourly Rate:</strong> ₹{{ currentBooking.hourly_rate }}
                </div>
              </div>
              <div class="col-md-6">
                <div class="booking-detail">
                  <i class="bi bi-info-circle text-info me-2"></i>
                  <strong>Status:</strong>
                  <span class="badge ms-2" :class="currentBooking.status === 1 ? 'bg-warning text-dark' : 'bg-info'">
                    {{ currentBooking.status_text }}
                  </span>
                </div>
              </div>
              <div class="col-md-6">
                <div class="booking-detail">
                  <i class="bi bi-calendar-check text-primary me-2"></i>
                  <strong>Reserved:</strong> {{ formatToIST(currentBooking.reserved_at) }}
                </div>
              </div>
              <div v-if="currentBooking.occupied_at" class="col-md-6">
                <div class="booking-detail">
                  <i class="bi bi-calendar-event text-success me-2"></i>
                  <strong>Occupied:</strong> {{ formatToIST(currentBooking.occupied_at) }}
                </div>
              </div>
              <div v-if="currentBooking.estimated_cost" class="col-12">
                <div class="alert alert-success mb-0">
                  <i class="bi bi-calculator-fill me-2"></i>
                  <strong>Estimated Cost:</strong> ₹{{ currentBooking.estimated_cost.toFixed(2) }}
                  <small v-if="currentBooking.duration_hours" class="ms-2">
                    ({{ currentBooking.duration_hours }} hours)
                  </small>
                </div>
              </div>
            </div>
            
            <div class="d-flex gap-2 mt-3 flex-wrap">
              <button 
                v-if="currentBooking.status === 1" 
                @click="occupySpot" 
                class="btn btn-success flex-fill">
                <i class="bi bi-check-circle me-2"></i>Occupy Spot
              </button>
              <button 
                v-if="currentBooking.status === 1 || currentBooking.status === 2" 
                @click="releaseSpot" 
                class="btn btn-danger flex-fill">
                <i class="bi bi-x-circle me-2"></i>
                {{ currentBooking.status === 1 ? 'Cancel Reservation' : 'Release Spot' }}
              </button>
            </div>
          </div>
        </div>
        
        <!-- Available Parking Lots -->
        <div v-else class="card shadow-sm">
          <div class="card-header bg-success text-white">
            <h4 class="mb-0"><i class="bi bi-p-square-fill me-2"></i>Available Parking Lots</h4>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table table-hover mb-0">
                <thead class="table-light">
                  <tr>
                    <th><i class="bi bi-building me-1"></i>Lot Name</th>
                    <th><i class="bi bi-geo-alt me-1"></i>Location</th>
                    <th class="d-none d-md-table-cell"><i class="bi bi-mailbox me-1"></i>PIN Code</th>
                    <th class="text-center"><i class="bi bi-check-circle me-1"></i>Available</th>
                    <th class="text-center"><i class="bi bi-currency-rupee me-1"></i>Rate/hr</th>
                    <th class="text-center">Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="lot in parkingLots" :key="lot.id">
                    <td><strong>{{ lot.name }}</strong></td>
                    <td>{{ lot.location }}</td>
                    <td class="d-none d-md-table-cell">{{ lot.pin_code }}</td>
                    <td class="text-center">
                      <span class="badge" :class="lot.capacity - lot.occupied > 0 ? 'bg-success' : 'bg-danger'">
                        {{ lot.capacity - lot.occupied }}
                      </span>
                    </td>
                    <td class="text-center"><strong>₹{{ lot.hourly_rate }}</strong></td>
                    <td class="text-center">
                      <button 
                        @click="reserveSpot(lot.id)" 
                        :disabled="lot.capacity - lot.occupied === 0"
                        class="btn btn-sm"
                        :class="lot.capacity - lot.occupied === 0 ? 'btn-secondary' : 'btn-primary'">
                        <i class="bi" :class="lot.capacity - lot.occupied === 0 ? 'bi-x-circle' : 'bi-plus-circle'"></i>
                        {{ lot.capacity - lot.occupied === 0 ? 'Full' : 'Reserve' }}
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
        
        <div v-if="error" class="alert alert-danger mt-3">
          <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.user-dashboard {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding-bottom: 40px;
}

.card {
  border: none;
  border-radius: 10px;
}

.card-header {
  border-bottom: none;
  border-radius: 10px 10px 0 0 !important;
}

.bg-gradient {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.info-badge {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 8px;
  border-left: 4px solid #0d6efd;
}

.stat-card {
  padding: 20px;
  border-radius: 10px;
  color: white;
  text-align: center;
  position: relative;
  overflow: hidden;
}

.stat-card .stat-icon {
  position: absolute;
  top: 10px;
  right: 10px;
  font-size: 2rem;
  opacity: 0.3;
}

.stat-card h6 {
  font-size: 0.85rem;
  opacity: 0.9;
  margin-bottom: 8px;
}

.stat-card h3 {
  font-size: 1.8rem;
  font-weight: bold;
}

.gradient-purple {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.gradient-green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.gradient-blue {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.gradient-orange {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.chart-card {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 10px;
}

.chart-wrapper {
  height: 250px;
}

.booking-detail {
  padding: 10px;
  background: #f8f9fa;
  border-radius: 6px;
  font-size: 0.95rem;
}

@media (max-width: 768px) {
  .navbar-nav {
    margin-top: 1rem;
  }
  
  .navbar-nav .btn {
    margin-top: 0.5rem;
    width: 100%;
  }
  
  .stat-card h3 {
    font-size: 1.5rem;
  }
  
  .chart-wrapper {
    height: 200px;
  }
}
</style>
