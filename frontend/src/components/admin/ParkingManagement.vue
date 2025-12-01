<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '../../services/api';

const router = useRouter();
const parkingLots = ref([]);
const newLot = ref({
  name: '',
  location: '',
  pin_code: '',
  capacity: '',
  hourly_rate: ''
});
const loading = ref(true);
const success = ref('');
const error = ref('');

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchParkingLots = async () => {
  try {
    loading.value = true;
    const response = await api.get('/parking-lots');
    parkingLots.value = response.data;
  } catch (err) {
    error.value = 'Failed to fetch parking lots';
  } finally {
    loading.value = false;
  }
};

const addParkingLot = async () => {
  success.value = '';
  error.value = '';
  try {
    await api.post('/parking-lots', newLot.value);
    newLot.value = { name: '', location: '', pin_code: '', capacity: '', hourly_rate: '' };
    success.value = 'Parking lot added successfully';
    await fetchParkingLots();
  } catch (err) {
    error.value = 'Failed to add parking lot';
  }
};

const deleteLot = async (id) => {
  if (confirm('Are you sure you want to delete this parking lot?')) {
    try {
      await api.delete(`/parking-lots/${id}`);
      await fetchParkingLots();
    } catch (err) {
      error.value = 'Failed to delete parking lot';
    }
  }
};

onMounted(() => {
  fetchParkingLots();
});
</script>

<template>
  <div class="parking-management-container">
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
      <div v-if="success" class="alert alert-success alert-dismissible fade show">
        <i class="bi bi-check-circle-fill me-2"></i>{{ success }}
        <button type="button" class="btn-close" @click="success = ''" aria-label="Close"></button>
      </div>
      
      <div v-if="error" class="alert alert-danger alert-dismissible fade show">
        <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
        <button type="button" class="btn-close" @click="error = ''" aria-label="Close"></button>
      </div>
      
      <div class="row g-4">
        <!-- Parking Lots Table -->
        <div class="col-12 col-xl-8">
          <div class="card shadow-sm">
            <div class="card-header bg-primary text-white">
              <h4 class="mb-0"><i class="bi bi-building me-2"></i>Available Parking Lots</h4>
            </div>
            <div class="card-body p-0">
              <div v-if="loading" class="text-center py-5">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
              </div>
              
              <div v-else>
                <div v-if="parkingLots.length > 0" class="table-responsive">
                  <table class="table table-hover table-striped mb-0">
                    <thead class="table-dark">
                      <tr>
                        <th class="text-center">#</th>
                        <th>Lot Name</th>
                        <th class="d-none d-md-table-cell">Location</th>
                        <th class="d-none d-lg-table-cell">PIN</th>
                        <th class="text-center">Capacity</th>
                        <th class="text-center">Occupied</th>
                        <th class="text-center d-none d-xl-table-cell">Details</th>
                        <th class="text-center">Rate/hr</th>
                        <th class="text-center">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="(lot, index) in parkingLots" :key="lot.id">
                        <td class="text-center">{{ index + 1 }}</td>
                        <td><strong>{{ lot.name }}</strong></td>
                        <td class="d-none d-md-table-cell">{{ lot.location }}</td>
                        <td class="d-none d-lg-table-cell">{{ lot.pin_code }}</td>
                        <td class="text-center">
                          <span class="badge bg-info">{{ lot.capacity }}</span>
                        </td>
                        <td class="text-center">
                          <span class="badge bg-warning text-dark">{{ lot.occupied }}</span>
                        </td>
                        <td class="text-center d-none d-xl-table-cell">
                          <router-link :to="`/admin/parking/${lot.id}/spots`" class="btn btn-sm btn-outline-info">
                            <i class="bi bi-list-ul me-1"></i>View
                          </router-link>
                        </td>
                        <td class="text-center"><strong>₹{{ lot.hourly_rate }}</strong></td>
                        <td class="text-center">
                          <div class="btn-group" role="group">
                            <router-link :to="`/admin/parking/${lot.id}/edit`" class="btn btn-sm btn-outline-primary">
                              <i class="bi bi-pencil-square"></i>
                            </router-link>
                            <button @click="deleteLot(lot.id)" class="btn btn-sm btn-outline-danger">
                              <i class="bi bi-trash"></i>
                            </button>
                          </div>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                
                <div v-else class="text-center py-5">
                  <i class="bi bi-inbox text-muted" style="font-size: 4rem;"></i>
                  <p class="text-muted mt-3 mb-0">No parking lots found.</p>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Add Parking Lot Form -->
        <div class="col-12 col-xl-4">
          <div class="card shadow-sm">
            <div class="card-header bg-success text-white">
              <h4 class="mb-0"><i class="bi bi-plus-circle me-2"></i>Add Parking Lot</h4>
            </div>
            <div class="card-body">
              <form @submit.prevent="addParkingLot">
                <div class="mb-3">
                  <label for="name" class="form-label">Name</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-building"></i></span>
                    <input type="text" class="form-control" id="name" v-model="newLot.name" required>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="location" class="form-label">Location</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-geo-alt-fill"></i></span>
                    <input type="text" class="form-control" id="location" v-model="newLot.location" required>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="pin_code" class="form-label">PIN Code</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-mailbox"></i></span>
                    <input type="text" class="form-control" id="pin_code" v-model="newLot.pin_code" required>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="capacity" class="form-label">Maximum Spots</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-hash"></i></span>
                    <input type="number" class="form-control" id="capacity" v-model="newLot.capacity" required min="1">
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="hourly_rate" class="form-label">Hourly Rate (₹)</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-currency-rupee"></i></span>
                    <input type="number" class="form-control" id="hourly_rate" v-model="newLot.hourly_rate" required min="0" step="0.01">
                  </div>
                </div>
                
                <div class="d-grid">
                  <button type="submit" class="btn btn-success">
                    <i class="bi bi-plus-circle me-2"></i>Add Parking Lot
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.parking-management-container {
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
  font-size: 0.9rem;
}

.table th {
  font-weight: 600;
  white-space: nowrap;
}

.table td {
  vertical-align: middle;
}

.input-group-text {
  background-color: #f8f9fa;
  border-right: none;
}

.form-control {
  border-left: none;
}

.form-control:focus {
  border-color: #ced4da;
  box-shadow: none;
}

.input-group:focus-within .input-group-text {
  border-color: #86b7fe;
}

.input-group:focus-within .form-control {
  border-color: #86b7fe;
  box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.25);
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
    font-size: 0.8rem;
  }
  
  .btn-group {
    flex-direction: column;
  }
  
  .btn-group .btn {
    margin-bottom: 0.25rem;
  }
}
</style>
