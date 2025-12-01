<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '../../services/api';

const router = useRouter();
const admin = ref({
  name: '',
  email: '',
  mobile: '',
  vehicle_number: ''
});
const newPassword = ref('');
const success = ref('');
const error = ref('');

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchProfile = async () => {
  try {
    const response = await api.get('/profile');
    admin.value = response.data;
  } catch (err) {
    error.value = 'Failed to fetch profile';
  }
};

const updateProfile = async () => {
  success.value = '';
  error.value = '';
  try {
    const data = { ...admin.value };
    if (newPassword.value) {
      data.password = newPassword.value;
    }
    await api.put('/profile', data);
    success.value = 'Profile updated successfully';
    newPassword.value = '';
  } catch (err) {
    error.value = 'Failed to update profile';
  }
};

onMounted(() => {
  fetchProfile();
});
</script>

<template>
  <div class="admin-profile-container">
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
              <router-link to="/admin/profile" class="nav-link active">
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
              <h3 class="mb-0"><i class="bi bi-person-circle me-2"></i>Edit Profile</h3>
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
              
              <form @submit.prevent="updateProfile">
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label for="name" class="form-label">Name</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-person-fill"></i></span>
                      <input type="text" class="form-control" id="name" v-model="admin.name" required>
                    </div>
                  </div>
                  
                  <div class="col-md-6 mb-3">
                    <label for="email" class="form-label">Email</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-envelope-fill"></i></span>
                      <input type="email" class="form-control" id="email" v-model="admin.email" disabled>
                    </div>
                    <small class="text-muted">Email cannot be changed</small>
                  </div>
                </div>
                
                <div class="row">
                  <div class="col-md-6 mb-3">
                    <label for="mobile" class="form-label">Mobile</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-phone-fill"></i></span>
                      <input type="tel" class="form-control" id="mobile" v-model="admin.mobile">
                    </div>
                  </div>
                  
                  <div class="col-md-6 mb-3">
                    <label for="vehicle-number" class="form-label">Vehicle Number</label>
                    <div class="input-group">
                      <span class="input-group-text"><i class="bi bi-car-front-fill"></i></span>
                      <input type="text" class="form-control text-uppercase" id="vehicle-number" v-model="admin.vehicle_number">
                    </div>
                  </div>
                </div>
                
                <hr class="my-4">
                
                <h5 class="mb-3">
                  <i class="bi bi-key-fill me-2"></i>Change Password (Optional)
                </h5>
                
                <div class="mb-3">
                  <label for="new-password" class="form-label">New Password</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-lock-fill"></i></span>
                    <input type="password" class="form-control" id="new-password" v-model="newPassword" placeholder="Leave blank to keep current password">
                  </div>
                </div>
                
                <div class="d-grid gap-2 d-md-flex justify-content-md-end">
                  <button type="submit" class="btn btn-primary btn-lg">
                    <i class="bi bi-check-circle me-2"></i>Update Profile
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
.admin-profile-container {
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

.form-control:disabled {
  background-color: #e9ecef;
  cursor: not-allowed;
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
