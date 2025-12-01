<script setup>
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import api from '../../services/api';

const router = useRouter();
const route = useRoute();
const spots = ref([]);
const loading = ref(true);

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchSpots = async () => {
  try {
    loading.value = true;
    const lotId = route.params.id;
    const response = await api.get(`/parking-lots/${lotId}`);
    spots.value = response.data.parking_spots || [];
  } catch (error) {
    console.error('Failed to fetch spots');
  } finally {
    loading.value = false;
  }
};

const getStatusText = (status) => {
  const statusMap = {
    0: 'Available',
    1: 'Reserved',
    2: 'Occupied'
  };
  return statusMap[status] || 'Unknown';
};

const getStatusBadge = (status) => {
  const badgeMap = {
    0: 'bg-success',
    1: 'bg-warning text-dark',
    2: 'bg-danger'
  };
  return badgeMap[status] || 'bg-secondary';
};

onMounted(() => {
  fetchSpots();
});
</script>

<template>
  <div class="spot-details-container">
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
              <router-link to="/admin" class="nav-link">
                <i class="bi bi-speedometer2 me-1"></i>Dashboard
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/admin/parking" class="nav-link active">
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
      <div class="card shadow-sm">
        <div class="card-header bg-primary text-white d-flex justify-content-between align-items-center">
          <h3 class="mb-0"><i class="bi bi-list-ul me-2"></i>Spot Details</h3>
          <router-link to="/admin/parking" class="btn btn-outline-light btn-sm">
            <i class="bi bi-arrow-left me-1"></i>Back
          </router-link>
        </div>
        <div class="card-body p-0">
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
          </div>
          
          <div v-else>
            <div v-if="spots.length > 0" class="table-responsive">
              <table class="table table-hover table-striped mb-0">
                <thead class="table-dark">
                  <tr>
                    <th class="text-center">Spot ID</th>
                    <th class="text-center">Spot Number</th>
                    <th class="text-center">Status</th>
                    <th>Booked By (Email)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="spot in spots" :key="spot.id">
                    <td class="text-center">{{ spot.id }}</td>
                    <td class="text-center">
                      <span class="badge bg-secondary fs-6">{{ spot.spot_number }}</span>
                    </td>
                    <td class="text-center">
                      <span class="badge" :class="getStatusBadge(spot.status)">
                        {{ getStatusText(spot.status) }}
                      </span>
                    </td>
                    <td>{{ spot.booked_by || '-' }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="bi bi-inbox text-muted" style="font-size: 4rem;"></i>
              <p class="text-muted mt-3 mb-0">No spots found.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.spot-details-container {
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
