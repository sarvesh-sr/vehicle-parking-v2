<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';

const router = useRouter();
const bookings = ref([]);
const loading = ref(true);

const fetchHistory = async () => {
  try {
    const response = await apiClient.get('/bookings/history');
    bookings.value = response.data;
  } catch (err) {
    console.error('Failed to fetch history');
  } finally {
    loading.value = false;
  }
};

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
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

const getStatusBadge = (status) => {
  const statusMap = {
    'Reserved': 'bg-warning text-dark',
    'Occupied': 'bg-info text-dark',
    'Released': 'bg-success',
    'Cancelled': 'bg-secondary'
  };
  return statusMap[status] || 'bg-secondary';
};

onMounted(() => {
  fetchHistory();
});
</script>

<template>
  <div class="history-container">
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
              <router-link to="/user" class="nav-link">
                <i class="bi bi-speedometer2 me-1"></i>Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/user/history" class="nav-link active">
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
    
    <div class="container">
      <div class="card shadow-sm">
        <div class="card-header bg-primary text-white">
          <h3 class="mb-0"><i class="bi bi-clock-history me-2"></i>Parking History</h3>
        </div>
        <div class="card-body p-0">
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
          </div>
          
          <div v-else>
            <div v-if="bookings.length > 0" class="table-responsive">
              <table class="table table-hover table-striped mb-0">
                <thead class="table-dark">
                  <tr>
                    <th class="text-center">#</th>
                    <th>Parking Lot</th>
                    <th class="text-center">Spot</th>
                    <th class="text-center">Status</th>
                    <th class="d-none d-md-table-cell">Reserved At</th>
                    <th class="d-none d-lg-table-cell">Occupied At</th>
                    <th class="d-none d-lg-table-cell">Released At</th>
                    <th class="text-center">Duration</th>
                    <th class="text-end">Cost</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(booking, index) in bookings" :key="booking.id">
                    <td class="text-center">{{ index + 1 }}</td>
                    <td>
                      <strong>{{ booking.parking_lot_name }}</strong>
                    </td>
                    <td class="text-center">
                      <span class="badge bg-secondary">{{ booking.spot_number }}</span>
                    </td>
                    <td class="text-center">
                      <span class="badge" :class="getStatusBadge(booking.status_text)">
                        {{ booking.status_text }}
                      </span>
                    </td>
                    <td class="d-none d-md-table-cell small">
                      {{ formatToIST(booking.reserved_at) }}
                    </td>
                    <td class="d-none d-lg-table-cell small">
                      {{ formatToIST(booking.occupied_at) }}
                    </td>
                    <td class="d-none d-lg-table-cell small">
                      {{ formatToIST(booking.released_at) }}
                    </td>
                    <td class="text-center">
                      <span v-if="booking.duration_hours !== null && booking.duration_hours !== undefined">
                        {{ booking.duration_hours }}h
                      </span>
                      <span v-else class="text-muted">-</span>
                    </td>
                    <td class="text-end">
                      <strong v-if="booking.cost" class="text-success">
                        ₹{{ parseFloat(booking.cost).toFixed(2) }}
                      </strong>
                      <span v-else class="text-muted">-</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="bi bi-inbox text-muted" style="font-size: 4rem;"></i>
              <p class="text-muted mt-3 mb-0">No parking history found.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.history-container {
  min-height: 100vh;
  background-color: #f8f9fa;
  padding-bottom: 40px;
}

.card {
  border: none;
  border-radius: 10px;
}

.card-header {
  border-bottom: none;
  border-radius: 10px 10px 0 0 !important;
  padding: 1.25rem;
}

.table {
  font-size: 0.95rem;
}

.table th {
  font-weight: 600;
  white-space: nowrap;
}

.table td {
  vertical-align: middle;
}

@media (max-width: 768px) {
  .navbar-nav {
    margin-top: 1rem;
  }
  
  .navbar-nav .btn {
    margin-top: 0.5rem;
    width: 100%;
  }
  
  .table {
    font-size: 0.85rem;
  }
}
</style>
