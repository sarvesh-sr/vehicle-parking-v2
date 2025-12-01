<template>
  <div class="edit-parking-container">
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
    
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-12 col-lg-8">
          <div class="card shadow-sm">
            <div class="card-header bg-primary text-white">
              <h3 class="mb-0"><i class="bi bi-pencil-square me-2"></i>Edit Parking Lot</h3>
            </div>
            <div class="card-body">
              <div v-if="success" class="alert alert-success alert-dismissible fade show">
                <i class="bi bi-check-circle-fill me-2"></i>{{ success }}
                <button type="button" class="btn-close" @click="success = ''" aria-label="Close"></button>
              </div>
              
              <div v-if="error" class="alert alert-danger alert-dismissible fade show">
                <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
                <button type="button" class="btn-close" @click="error = ''" aria-label="Close"></button>
              </div>
              
              <form @submit.prevent="saveChanges">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label for="name" class="form-label">Name</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-building"></i></span>
                      <input type="text" class="form-control" id="name" v-model="parkingLot.name" required>
                    </div>
                  </div>
                  
                  <div class="col-md-6 mb-3">
                    <label for="location" class="form-label">Location</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-geo-alt-fill"></i></span>
                      <input type="text" class="form-control" id="location" v-model="parkingLot.location" required>
                    </div>
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-4 mb-3">
                    <label for="pin_code" class="form-label">PIN Code</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-mailbox"></i></span>
                      <input type="text" class="form-control" id="pin_code" v-model="parkingLot.pin_code" required>
                    </div>
                  </div>
                  
                  <div class="col-md-4 mb-3">
                    <label for="capacity" class="form-label">Maximum Spots</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-hash"></i></span>
                      <input type="number" class="form-control" id="capacity" v-model="parkingLot.capacity" required min="1">
                    </div>
                  </div>
                  
                  <div class="col-md-4 mb-3">
                    <label for="hourly_rate" class="form-label">Hourly Rate (₹)</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-currency-rupee"></i></span>
                      <input type="number" class="form-control" id="hourly_rate" v-model="parkingLot.hourly_rate" required min="0" step="0.01">
                    </div>
                  </div>
                </div>
                
                <div class="d-grid gap-2 d-md-flex justify-content-md-between mt-4">
                  <button type="button" @click="deleteParkingLot" class="btn btn-danger btn-lg">
                    <i class="bi bi-trash me-2"></i>Delete Parking Lot
                  </button>
                  <div class="d-grid gap-2 d-md-flex">
                    <router-link to="/admin/parking" class="btn btn-secondary btn-lg">
                      <i class="bi bi-arrow-left me-2"></i>Cancel
                    </router-link>
                    <button type="submit" class="btn btn-primary btn-lg">
                      <i class="bi bi-check-circle me-2"></i>Save Changes
                    </button>
                  </div>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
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
      },
      success: '',
      error: ''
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
      } catch (err) {
        this.error = 'Failed to fetch parking lot';
      }
    },
    
    async saveChanges() {
      this.success = '';
      this.error = '';
      try {
        const lotId = this.route.params.id;
        await api.put(`/parking-lots/${lotId}`, this.parkingLot);
        this.success = 'Parking lot updated successfully';
        setTimeout(() => {
          this.router.push('/admin/parking');
        }, 1500);
      } catch (err) {
        this.error = 'Failed to update parking lot';
      }
    },
    
    async deleteParkingLot() {
      if (confirm('Are you sure you want to delete this parking lot?')) {
        try {
          const lotId = this.route.params.id;
          await api.delete(`/parking-lots/${lotId}`);
          this.router.push('/admin/parking');
        } catch (err) {
          this.error = 'Failed to delete parking lot';
        }
      }
    }
  }
};
</script>

<style scoped>
.edit-parking-container {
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
}
</style>
