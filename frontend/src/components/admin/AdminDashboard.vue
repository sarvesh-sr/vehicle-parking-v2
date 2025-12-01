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
    <nav class="navbar">
      <router-link to="/admin">Dashboard</router-link> | 
      <router-link to="/admin/parking">Parking</router-link> | 
      <router-link to="/admin/users">Users</router-link> | 
      <router-link to="/admin/bookings">Bookings</router-link> | 
      <router-link to="/admin/profile">Profile</router-link> | 
      <button @click="handleLogout">Logout</button>
    </nav>

    <div class="dashboard-content">
      <h1>Admin Dashboard</h1>

      <div v-if="loading" class="loading">Loading statistics...</div>

      <div v-else class="stats-container">
        <!-- Summary Cards -->
        <div class="cards-grid">
          <div class="stat-card">
            <h3>Total Revenue</h3>
            <p class="stat-value">₹{{ revenueStats?.total_revenue.toFixed(2) }}</p>
            <p class="stat-label">All Time</p>
          </div>
          
          <div class="stat-card">
            <h3>Today's Revenue</h3>
            <p class="stat-value">₹{{ revenueStats?.today.toFixed(2) }}</p>
            <p class="stat-label">Last 24 hours</p>
          </div>
          
          <div class="stat-card">
            <h3>Total Bookings</h3>
            <p class="stat-value">{{ bookingStats?.total_bookings }}</p>
            <p class="stat-label">Active: {{ bookingStats?.active_bookings }}</p>
          </div>
          
          <div class="stat-card">
            <h3>Occupancy Rate</h3>
            <p class="stat-value">{{ parkingStats?.occupancy_rate }}%</p>
            <p class="stat-label">{{ parkingStats?.occupied_spots }} / {{ parkingStats?.total_spots }} spots</p>
          </div>

          <div class="stat-card">
            <h3>Total Users</h3>
            <p class="stat-value">{{ userStats?.total_users }}</p>
            <p class="stat-label">Active: {{ userStats?.active_users }}</p>
          </div>

          <div class="stat-card">
            <h3>Avg Duration</h3>
            <p class="stat-value">{{ bookingStats?.average_duration_hours }}h</p>
            <p class="stat-label">Per Booking</p>
          </div>
        </div>

        <!-- Charts Section -->
        <div class="charts-section">
          <h2>Analytics</h2>

          <!-- Revenue Charts -->
          <div class="charts-row">
            <div class="chart-container">
              <h3>Revenue Trend (Last 7 Days)</h3>
              <div class="chart-wrapper">
                <LineChart v-if="revenueTrendChartData()" :data="revenueTrendChartData()" />
              </div>
            </div>

            <div class="chart-container">
              <h3>Revenue by Parking Lot</h3>
              <div class="chart-wrapper">
                <BarChart v-if="revenueByLotChartData()" :data="revenueByLotChartData()" />
              </div>
            </div>
          </div>

          <!-- Parking Charts -->
          <div class="charts-row">
            <div class="chart-container">
              <h3>Spot Occupancy</h3>
              <div class="chart-wrapper">
                <DoughnutChart v-if="occupancyChartData()" :data="occupancyChartData()" />
              </div>
            </div>

            <div class="chart-container">
              <h3>Utilization by Parking Lot</h3>
              <div class="chart-wrapper">
                <BarChart v-if="utilizationChartData()" :data="utilizationChartData()" />
              </div>
            </div>
          </div>

          <!-- Booking Charts -->
          <div class="charts-row">
            <div class="chart-container">
              <h3>Booking Status Breakdown</h3>
              <div class="chart-wrapper">
                <PieChart v-if="bookingStatusChartData()" :data="bookingStatusChartData()" />
              </div>
            </div>

            <div class="chart-container">
              <h3>Daily Bookings (Last 7 Days)</h3>
              <div class="chart-wrapper">
                <BarChart v-if="dailyBookingsChartData()" :data="dailyBookingsChartData()" />
              </div>
            </div>
          </div>
        </div>

        <!-- Additional Info -->
        <div class="info-section">
          <h2>Quick Stats</h2>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">Most Popular Lot:</span>
              <span class="info-value">{{ parkingStats?.most_popular_lot.name }} ({{ parkingStats?.most_popular_lot.bookings }} bookings)</span>
            </div>
            <div class="info-item">
              <span class="info-label">This Week Revenue:</span>
              <span class="info-value">₹{{ revenueStats?.this_week.toFixed(2) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">This Month Revenue:</span>
              <span class="info-value">₹{{ revenueStats?.this_month.toFixed(2) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Avg Revenue/Booking:</span>
              <span class="info-value">₹{{ revenueStats?.average_per_booking.toFixed(2) }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">New Users This Week:</span>
              <span class="info-value">{{ userStats?.new_this_week }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Bookings This Week:</span>
              <span class="info-value">{{ bookingStats?.this_week }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-dashboard {
  padding: 20px;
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

.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.stat-card {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  border-left: 4px solid #3b82f6;
}

.stat-card h3 {
  margin: 0 0 15px 0;
  color: #6b7280;
  font-size: 14px;
  font-weight: 600;
  text-transform: uppercase;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #1f2937;
  margin: 10px 0;
}

.stat-label {
  color: #9ca3af;
  font-size: 14px;
  margin: 5px 0 0 0;
}

.charts-section {
  margin-bottom: 40px;
}

.charts-section h2 {
  margin-bottom: 25px;
  color: #1f2937;
}

.charts-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 25px;
  margin-bottom: 25px;
}

.chart-container {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.chart-container h3 {
  margin: 0 0 20px 0;
  color: #374151;
  font-size: 16px;
  font-weight: 600;
}

.chart-wrapper {
  height: 300px;
}

.info-section {
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.info-section h2 {
  margin: 0 0 20px 0;
  color: #1f2937;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 15px;
}

.info-item {
  padding: 15px;
  background: #f9fafb;
  border-radius: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-label {
  color: #6b7280;
  font-weight: 500;
}

.info-value {
  color: #1f2937;
  font-weight: 600;
}
</style>