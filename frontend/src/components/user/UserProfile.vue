<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';
import { validateName, validateMobile, validateVehicleNumber, validatePassword } from '../../utils/validation';

const router = useRouter();
const user = ref({
  name: '',
  email: '',
  mobile: '',
  vehicle_number: ''
});
const password = ref('');
const confirmPassword = ref('');
const loading = ref(true);
const error = ref('');
const success = ref('');
const errors = ref({});

const fetchProfile = async () => {
  try {
    const response = await apiClient.get('/profile');
    user.value = response.data;
  } catch (err) {
    error.value = 'Failed to load profile';
  } finally {
    loading.value = false;
  }
};

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const validateForm = () => {
  errors.value = {};
  
  const nameValidation = validateName(user.value.name);
  if (!nameValidation.valid) {
    errors.value.name = nameValidation.message;
  }
  
  const mobileValidation = validateMobile(user.value.mobile);
  if (!mobileValidation.valid) {
    errors.value.mobile = mobileValidation.message;
  }
  
  const vehicleValidation = validateVehicleNumber(user.value.vehicle_number);
  if (!vehicleValidation.valid) {
    errors.value.vehicle_number = vehicleValidation.message;
  }
  
  if (password.value) {
    const passwordValidation = validatePassword(password.value);
    if (!passwordValidation.valid) {
      errors.value.password = passwordValidation.message;
    }
    
    if (password.value !== confirmPassword.value) {
      errors.value.confirmPassword = 'Passwords do not match';
    }
  }
  
  return Object.keys(errors.value).length === 0;
};

const updateProfile = async () => {
  error.value = '';
  success.value = '';
  
  if (!validateForm()) {
    return;
  }
  
  try {
    const updateData = {
      name: user.value.name,
      mobile: user.value.mobile,
      vehicle_number: user.value.vehicle_number
    };
    
    if (password.value) {
      updateData.password = password.value;
    }
    
    await apiClient.put('/profile', updateData);
    success.value = 'Profile updated successfully!';
    password.value = '';
    confirmPassword.value = '';
    await fetchProfile();
  } catch (err) {
    error.value = err.response?.data?.message || 'Failed to update profile';
  }
};

onMounted(() => {
  fetchProfile();
});
</script>

<template>
  <div class="profile-container">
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
              <router-link to="/user/history" class="nav-link">
                <i class="bi bi-clock-history me-1"></i>History
              </router-link>
            </li>
            <li class="nav-item">
              <router-link to="/user/profile" class="nav-link active">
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
              <h3 class="mb-0"><i class="bi bi-person-circle me-2"></i>My Profile</h3>
            </div>
            <div class="card-body">
              <div v-if="loading" class="text-center py-5">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
              </div>
              
              <div v-else>
                <div v-if="error" class="alert alert-danger alert-dismissible fade show">
                  <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
                  <button type="button" class="btn-close" @click="error = ''" aria-label="Close"></button>
                </div>
                
                <div v-if="success" class="alert alert-success alert-dismissible fade show">
                  <i class="bi bi-check-circle-fill me-2"></i>{{ success }}
                  <button type="button" class="btn-close" @click="success = ''" aria-label="Close"></button>
                </div>
                
                <form @submit.prevent="updateProfile">
                  <div class="row">
                    <div class="col-md-6 mb-3">
                      <label for="name" class="form-label">Full Name</label>
                      <div class="input-group">
                        <span class="input-group-text"><i class="bi bi-person-fill"></i></span>
                        <input 
                          v-model="user.name" 
                          type="text" 
                          class="form-control" 
                          :class="{ 'is-invalid': errors.name }"
                          id="name"
                        />
                        <div v-if="errors.name" class="invalid-feedback">{{ errors.name }}</div>
                      </div>
                    </div>
                    
                    <div class="col-md-6 mb-3">
                      <label for="email" class="form-label">Email</label>
                      <div class="input-group">
                        <span class="input-group-text"><i class="bi bi-envelope-fill"></i></span>
                        <input 
                          v-model="user.email" 
                          type="email" 
                          class="form-control" 
                          id="email"
                          disabled 
                        />
                      </div>
                      <small class="text-muted">Email cannot be changed</small>
                    </div>
                  </div>
                  
                  <div class="row">
                    <div class="col-md-6 mb-3">
                      <label for="mobile" class="form-label">Mobile Number</label>
                      <div class="input-group">
                        <span class="input-group-text"><i class="bi bi-phone-fill"></i></span>
                        <input 
                          v-model="user.mobile" 
                          type="tel" 
                          class="form-control" 
                          :class="{ 'is-invalid': errors.mobile }"
                          id="mobile"
                        />
                        <div v-if="errors.mobile" class="invalid-feedback">{{ errors.mobile }}</div>
                      </div>
                    </div>
                    
                    <div class="col-md-6 mb-3">
                      <label for="vehicle" class="form-label">Vehicle Number</label>
                      <div class="input-group">
                        <span class="input-group-text"><i class="bi bi-car-front-fill"></i></span>
                        <input 
                          v-model="user.vehicle_number" 
                          type="text" 
                          class="form-control text-uppercase" 
                          :class="{ 'is-invalid': errors.vehicle_number }"
                          id="vehicle"
                        />
                        <div v-if="errors.vehicle_number" class="invalid-feedback">{{ errors.vehicle_number }}</div>
                      </div>
                    </div>
                  </div>
                  
                  <hr class="my-4">
                  
                  <h5 class="mb-3">
                    <i class="bi bi-key-fill me-2"></i>Change Password (Optional)
                  </h5>
                  
                  <div class="row">
                    <div class="col-md-6 mb-3">
                      <label for="password" class="form-label">New Password</label>
                      <div class="input-group">
                        <span class="input-group-text"><i class="bi bi-lock-fill"></i></span>
                        <input 
                          v-model="password" 
                          type="password" 
                          class="form-control" 
                          :class="{ 'is-invalid': errors.password }"
                          id="password"
                        />
                        <div v-if="errors.password" class="invalid-feedback">{{ errors.password }}</div>
                      </div>
                    </div>
                    
                    <div class="col-md-6 mb-3">
                      <label for="confirmPassword" class="form-label">Confirm Password</label>
                      <div class="input-group">
                        <span class="input-group-text"><i class="bi bi-lock-fill"></i></span>
                        <input 
                          v-model="confirmPassword" 
                          type="password" 
                          class="form-control" 
                          :class="{ 'is-invalid': errors.confirmPassword }"
                          id="confirmPassword"
                        />
                        <div v-if="errors.confirmPassword" class="invalid-feedback">{{ errors.confirmPassword }}</div>
                      </div>
                    </div>
                  </div>
                  
                  <div class="d-grid gap-2 d-md-flex justify-content-md-end mt-4">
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
  </div>
</template>

<style scoped>
.profile-container {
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
