<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';
import LineChart from '../charts/LineChart.vue';
import BarChart from '../charts/BarChart.vue';
import PieChart from '../charts/PieChart.vue';
import DoughnutChart from '../charts/DoughnutChart.vue';

const router = useRouter();

const parkingStats = ref(null);
const revenueStats = ref(null);
const bookingStats = ref(null);
const userStats = ref(null);
const loading = ref(true);

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchStatistics = async () => {
  const token = localStorage.getItem('token');
  const headers = { Authorization: `Bearer ${token}` };
  
  try {
    const [parking, revenue, bookings, users] = await Promise.all([
      axios.get('http://127.0.0.1:5000/api/admin/stats/parking', { headers }),
      axios.get('http://127.0.0.1:5000/api/admin/stats/revenue', { headers }),
      axios.get('http://127.0.0.1:5000/api/admin/stats/bookings', { headers }),
      axios.get('http://127.0.0.1:5000/api/admin/stats/users', { headers })
    ]);
    
    parkingStats.value = parking.data;
    revenueStats.value = revenue.data;
    bookingStats.value = bookings.data;
    userStats.value = users.data;
    loading.value = false;
  } catch (error) {
    console.error('Failed to fetch statistics:', error);
    loading.value = false;
  }
};

// Chart data computed properties
const occupancyChartData = () => {
  if (!parkingStats.value) return null;
  
  return {
    labels: ['Occupied', 'Available'],
    datasets: [{
      label: 'Parking Spots',
      data: [parkingStats.value.occupied_spots, parkingStats.value.available_spots],
      backgroundColor: ['#ef4444', '#22c55e'],
      borderWidth: 0
    }]
  };
};

const utilizationChartData = () => {
  if (!parkingStats.value) return null;
  
  return {
    labels: parkingStats.value.utilization_by_lot.map(lot => lot.name),
    datasets: [{
      label: 'Utilization Rate (%)',
      data: parkingStats.value.utilization_by_lot.map(lot => lot.utilization_rate),
      backgroundColor: '#3b82f6',
      borderWidth: 0
    }]
  };
};

const revenueByLotChartData = () => {
  if (!revenueStats.value) return null;
  
  return {
    labels: revenueStats.value.by_parking_lot.map(lot => lot.name),
    datasets: [{
      label: 'Revenue',
      data: revenueStats.value.by_parking_lot.map(lot => lot.revenue),
      backgroundColor: '#10b981',
      borderWidth: 0
    }],
    isRevenue: true
  };
};

const revenueTrendChartData = () => {
  if (!revenueStats.value) return null;
  
  return {
    labels: revenueStats.value.trend.map(item => {
      const date = new Date(item.date);
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }),
    datasets: [{
      label: 'Daily Revenue',
      data: revenueStats.value.trend.map(item => item.revenue),
      backgroundColor: 'rgba(16, 185, 129, 0.2)',
      borderColor: '#10b981',
      borderWidth: 2,
      fill: true,
      tension: 0.4
    }],
    isRevenue: true
  };
};

const bookingStatusChartData = () => {
  if (!bookingStats.value) return null;
  
  const colors = {
    'Reserved': '#f59e0b',
    'Occupied': '#3b82f6',
    'Released': '#10b981',
    'Cancelled': '#ef4444'
  };
  
  return {
    labels: bookingStats.value.status_breakdown.map(item => item.status),
    datasets: [{
      label: 'Bookings',
      data: bookingStats.value.status_breakdown.map(item => item.count),
      backgroundColor: bookingStats.value.status_breakdown.map(item => colors[item.status] || '#6b7280'),
      borderWidth: 0
    }]
  };
};

const dailyBookingsChartData = () => {
  if (!bookingStats.value) return null;
  
  return {
    labels: bookingStats.value.daily_trend.map(item => {
      const date = new Date(item.date);
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }),
    datasets: [{
      label: 'Bookings',
      data: bookingStats.value.daily_trend.map(item => item.count),
      backgroundColor: '#8b5cf6',
      borderWidth: 0
    }]
  };
};

onMounted(() => {
  fetchStatistics();
});
</script>

<template>
  <div class="admin-dashboard">
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
      <div class="container-fluid">
        <a class="navbar-brand" href="#">
          <i class="bi bi-speedometer2 me-2"></i>Admin Panel
        </a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav ms-auto">
            <li class="nav-item">
              <router-link to="/admin" class="nav-link active">
                <i class="bi bi-speedometer2 me-1"></i>Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/admin/parking" class="nav-link">
                <i class="bi bi-p-square me-1"></i>Parking
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/admin/users" class="nav-link">
                <i class="bi bi-people me-1"></i>Users
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/admin/bookings" class="nav-link">
                <i class="bi bi-calendar-check me-1"></i>Bookings
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/admin/profile" class="nav-link">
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
      <h1 class="mb-4">Admin Dashboard</h1>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status" style="width: 3rem; height: 3rem;">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="mt-3">Loading statistics...</p>
      </div>

      <div v-else class="stats-container">
        <!-- Summary Cards -->
        <div class="row g-3 mb-4">
          <div class="col-6 col-md-4 col-lg-2">
            <div class="card stat-card border-0 shadow-sm h-100">
              <div class="card-body text-center">
                <i class="bi bi-currency-rupee stat-icon text-success"></i>
                <h6 class="card-subtitle mb-2 text-muted small">Total Revenue</h6>
                <h4 class="card-title mb-0">₹{{ revenueStats?.total_revenue.toFixed(2) }}</h4>
                <small class="text-muted">All Time</small>
              </div>
            </div>
          </div>
          
          <div class="col-6 col-md-4 col-lg-2">
            <div class="card stat-card border-0 shadow-sm h-100">
              <div class="card-body text-center">
                <i class="bi bi-calendar-day stat-icon text-primary"></i>
                <h6 class="card-subtitle mb-2 text-muted small">Today's Revenue</h6>
                <h4 class="card-title mb-0">₹{{ revenueStats?.today.toFixed(2) }}</h4>
                <small class="text-muted">Last 24 hours</small>
              </div>
            </div>
          </div>
          
          <div class="col-6 col-md-4 col-lg-2">
            <div class="card stat-card border-0 shadow-sm h-100">
              <div class="card-body text-center">
                <i class="bi bi-calendar-check stat-icon text-info"></i>
                <h6 class="card-subtitle mb-2 text-muted small">Total Bookings</h6>
                <h4 class="card-title mb-0">{{ bookingStats?.total_bookings }}</h4>
                <small class="text-muted">Active: {{ bookingStats?.active_bookings }}</small>
              </div>
            </div>
          </div>
          
          <div class="col-6 col-md-4 col-lg-2">
            <div class="card stat-card border-0 shadow-sm h-100">
              <div class="card-body text-center">
                <i class="bi bi-pie-chart stat-icon text-warning"></i>
                <h6 class="card-subtitle mb-2 text-muted small">Occupancy Rate</h6>
                <h4 class="card-title mb-0">{{ parkingStats?.occupancy_rate }}%</h4>
                <small class="text-muted">{{ parkingStats?.occupied_spots }} / {{ parkingStats?.total_spots }} spots</small>
              </div>
            </div>
          </div>

          <div class="col-6 col-md-4 col-lg-2">
            <div class="card stat-card border-0 shadow-sm h-100">
              <div class="card-body text-center">
                <i class="bi bi-people stat-icon text-danger"></i>
                <h6 class="card-subtitle mb-2 text-muted small">Total Users</h6>
                <h4 class="card-title mb-0">{{ userStats?.total_users }}</h4>
                <small class="text-muted">Active: {{ userStats?.active_users }}</small>
              </div>
            </div>
          </div>

          <div class="col-6 col-md-4 col-lg-2">
            <div class="card stat-card border-0 shadow-sm h-100">
              <div class="card-body text-center">
                <i class="bi bi-clock stat-icon text-secondary"></i>
                <h6 class="card-subtitle mb-2 text-muted small">Avg Duration</h6>
                <h4 class="card-title mb-0">{{ bookingStats?.average_duration_hours }}h</h4>
                <small class="text-muted">Per Booking</small>
              </div>
            </div>
          </div>
        </div>

        <!-- Charts Section -->
        <div class="charts-section">
          <h2 class="mb-4">Analytics</h2>

          <!-- Revenue Charts -->
          <div class="row g-4 mb-4">
            <div class="col-12 col-lg-6">
              <div class="card border-0 shadow-sm h-100">
                <div class="card-header bg-transparent border-0">
                  <h5 class="mb-0"><i class="bi bi-graph-up me-2"></i>Revenue Trend (Last 7 Days)</h5>
                </div>
                <div class="card-body">
                  <div class="chart-wrapper">
                    <LineChart v-if="revenueTrendChartData()" :data="revenueTrendChartData()" />
                  </div>
                </div>
              </div>
            </div>

            <div class="col-12 col-lg-6">
              <div class="card border-0 shadow-sm h-100">
                <div class="card-header bg-transparent border-0">
                  <h5 class="mb-0"><i class="bi bi-bar-chart me-2"></i>Revenue by Parking Lot</h5>
                </div>
                <div class="card-body">
                  <div class="chart-wrapper">
                    <BarChart v-if="revenueByLotChartData()" :data="revenueByLotChartData()" />
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Parking Charts -->
          <div class="row g-4 mb-4">
            <div class="col-12 col-lg-6">
              <div class="card border-0 shadow-sm h-100">
                <div class="card-header bg-transparent border-0">
                  <h5 class="mb-0"><i class="bi bi-pie-chart me-2"></i>Spot Occupancy</h5>
                </div>
                <div class="card-body">
                  <div class="chart-wrapper">
                    <DoughnutChart v-if="occupancyChartData()" :data="occupancyChartData()" />
                  </div>
                </div>
              </div>
            </div>

            <div class="col-12 col-lg-6">
              <div class="card border-0 shadow-sm h-100">
                <div class="card-header bg-transparent border-0">
                  <h5 class="mb-0"><i class="bi bi-bar-chart-line me-2"></i>Utilization by Parking Lot</h5>
                </div>
                <div class="card-body">
                  <div class="chart-wrapper">
                    <BarChart v-if="utilizationChartData()" :data="utilizationChartData()" />
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Booking Charts -->
          <div class="row g-4 mb-4">
            <div class="col-12 col-lg-6">
              <div class="card border-0 shadow-sm h-100">
                <div class="card-header bg-transparent border-0">
                  <h5 class="mb-0"><i class="bi bi-pie-chart-fill me-2"></i>Booking Status Breakdown</h5>
                </div>
                <div class="card-body">
                  <div class="chart-wrapper">
                    <PieChart v-if="bookingStatusChartData()" :data="bookingStatusChartData()" />
                  </div>
                </div>
              </div>
            </div>

            <div class="col-12 col-lg-6">
              <div class="card border-0 shadow-sm h-100">
                <div class="card-header bg-transparent border-0">
                  <h5 class="mb-0"><i class="bi bi-graph-up-arrow me-2"></i>Daily Bookings (Last 7 Days)</h5>
                </div>
                <div class="card-body">
                  <div class="chart-wrapper">
                    <BarChart v-if="dailyBookingsChartData()" :data="dailyBookingsChartData()" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Additional Info -->
        <div class="card border-0 shadow-sm">
          <div class="card-header bg-transparent border-0">
            <h5 class="mb-0"><i class="bi bi-info-circle me-2"></i>Quick Stats</h5>
          </div>
          <div class="card-body">
            <div class="row g-3">
              <div class="col-12 col-md-6 col-lg-4">
                <div class="info-item p-3 bg-light rounded">
                  <div class="d-flex justify-content-between align-items-center">
                    <span class="text-muted">Most Popular Lot:</span>
                    <strong>{{ parkingStats?.most_popular_lot.name }} ({{ parkingStats?.most_popular_lot.bookings }})</strong>
                  </div>
                </div>
              </div>
              <div class="col-12 col-md-6 col-lg-4">
                <div class="info-item p-3 bg-light rounded">
                  <div class="d-flex justify-content-between align-items-center">
                    <span class="text-muted">This Week Revenue:</span>
                    <strong class="text-success">₹{{ revenueStats?.this_week.toFixed(2) }}</strong>
                  </div>
                </div>
              </div>
              <div class="col-12 col-md-6 col-lg-4">
                <div class="info-item p-3 bg-light rounded">
                  <div class="d-flex justify-content-between align-items-center">
                    <span class="text-muted">This Month Revenue:</span>
                    <strong class="text-success">₹{{ revenueStats?.this_month.toFixed(2) }}</strong>
                  </div>
                </div>
              </div>
              <div class="col-12 col-md-6 col-lg-4">
                <div class="info-item p-3 bg-light rounded">
                  <div class="d-flex justify-content-between align-items-center">
                    <span class="text-muted">Avg Revenue/Booking:</span>
                    <strong class="text-success">₹{{ revenueStats?.average_per_booking.toFixed(2) }}</strong>
                  </div>
                </div>
              </div>
              <div class="col-12 col-md-6 col-lg-4">
                <div class="info-item p-3 bg-light rounded">
                  <div class="d-flex justify-content-between align-items-center">
                    <span class="text-muted">New Users This Week:</span>
                    <strong class="text-primary">{{ userStats?.new_this_week }}</strong>
                  </div>
                </div>
              </div>
              <div class="col-12 col-md-6 col-lg-4">
                <div class="info-item p-3 bg-light rounded">
                  <div class="d-flex justify-content-between align-items-center">
                    <span class="text-muted">Bookings This Week:</span>
                    <strong class="text-info">{{ bookingStats?.this_week }}</strong>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-dashboard {
  min-height: 100vh;
  background-color: #f8f9fa;
  padding-bottom: 40px;
}

.stat-card {
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  font-size: 2rem;
  opacity: 0.7;
}

.card-title {
  font-weight: 700;
}

.chart-wrapper {
  height: 300px;
}

@media (max-width: 768px) {
  .navbar-nav {
    margin-top: 1rem;
  }
  
  .navbar-nav .btn {
    margin-top: 0.5rem;
    width: 100%;
  }
  
  .chart-wrapper {
    height: 250px;
  }
  
  h1 {
    font-size: 1.75rem;
  }
  
  h2 {
    font-size: 1.5rem;
  }
}

@media (max-width: 576px) {
  .chart-wrapper {
    height: 200px;
  }
  
  .stat-card h4 {
    font-size: 1.25rem;
  }
}
</style>