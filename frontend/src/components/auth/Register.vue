<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';
import { validateEmail, validatePassword, validateName, validateMobile, validateVehicleNumber } from '../../utils/validation';

const name = ref('');
const email = ref('');
const mobile = ref('');
const vehicleNumber = ref('');
const password = ref('');
const confirmPassword = ref('');
const error = ref('');
const loading = ref(false);
const errors = ref({});
const router = useRouter();

const validateForm = () => {
  errors.value = {};
  
  const nameValidation = validateName(name.value);
  if (!nameValidation.valid) {
    errors.value.name = nameValidation.message;
  }
  
  const emailValidation = validateEmail(email.value);
  if (!emailValidation.valid) {
    errors.value.email = emailValidation.message;
  }
  
  const mobileValidation = validateMobile(mobile.value);
  if (!mobileValidation.valid) {
    errors.value.mobile = mobileValidation.message;
  }
  
  const vehicleValidation = validateVehicleNumber(vehicleNumber.value);
  if (!vehicleValidation.valid) {
    errors.value.vehicleNumber = vehicleValidation.message;
  }
  
  const passwordValidation = validatePassword(password.value);
  if (!passwordValidation.valid) {
    errors.value.password = passwordValidation.message;
  }
  
  if (password.value !== confirmPassword.value) {
    errors.value.confirmPassword = 'Passwords do not match';
  }
  
  return Object.keys(errors.value).length === 0;
};

const handleRegister = async () => {
  error.value = '';
  
  if (!validateForm()) {
    return;
  }
  
  loading.value = true;
  
  try {
    await apiClient.post('/register', {
      name: name.value,
      email: email.value,
      mobile: mobile.value,
      vehicle_number: vehicleNumber.value,
      password: password.value
    });
    
    const loginResponse = await apiClient.post('/login', {
      email: email.value,
      password: password.value
    });
    
    localStorage.setItem('token', loginResponse.data.access_token);
    localStorage.setItem('role', loginResponse.data.role);
    
    if (loginResponse.data.role === 'admin') {
      router.push('/admin');
    } else {
      router.push('/user');
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Registration failed';
  } finally {
    loading.value = false;
  }
};
</script>

<template>
  <div class="auth-container">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-12 col-sm-10 col-md-8 col-lg-6 col-xl-5">
          <div class="card shadow-lg border-0 rounded-lg mt-5">
            <div class="card-header bg-success text-white text-center py-4">
              <h2 class="mb-0">
                <i class="bi bi-person-plus-fill me-2"></i>Register
              </h2>
            </div>
            <div class="card-body p-4">
              <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
                <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
                <button type="button" class="btn-close" @click="error = ''" aria-label="Close"></button>
              </div>
              
              <form @submit.prevent="handleRegister">
                <div class="mb-3">
                  <label for="name" class="form-label">Full Name</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-person-fill"></i></span>
                    <input 
                      type="text" 
                      class="form-control" 
                      :class="{ 'is-invalid': errors.name }"
                      id="name" 
                      v-model="name" 
                      placeholder="Enter your full name"
                      autocomplete="name"
                    />
                    <div v-if="errors.name" class="invalid-feedback">
                      {{ errors.name }}
                    </div>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="email" class="form-label">Email Address</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-envelope-fill"></i></span>
                    <input 
                      type="email" 
                      class="form-control" 
                      :class="{ 'is-invalid': errors.email }"
                      id="email" 
                      v-model="email" 
                      placeholder="Enter your email"
                      autocomplete="email"
                    />
                    <div v-if="errors.email" class="invalid-feedback">
                      {{ errors.email }}
                    </div>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="mobile" class="form-label">Mobile Number <small class="text-muted">(Optional)</small></label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-phone-fill"></i></span>
                    <input 
                      type="tel" 
                      class="form-control" 
                      :class="{ 'is-invalid': errors.mobile }"
                      id="mobile" 
                      v-model="mobile" 
                      placeholder="10-digit mobile number"
                      autocomplete="tel"
                    />
                    <div v-if="errors.mobile" class="invalid-feedback">
                      {{ errors.mobile }}
                    </div>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="vehicle" class="form-label">Vehicle Number <small class="text-muted">(Optional)</small></label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-car-front-fill"></i></span>
                    <input 
                      type="text" 
                      class="form-control text-uppercase" 
                      :class="{ 'is-invalid': errors.vehicleNumber }"
                      id="vehicle" 
                      v-model="vehicleNumber" 
                      placeholder="e.g., MH12AB1234"
                    />
                    <div v-if="errors.vehicleNumber" class="invalid-feedback">
                      {{ errors.vehicleNumber }}
                    </div>
                  </div>
                </div>
                
                <div class="mb-3">
                  <label for="password" class="form-label">Password</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-lock-fill"></i></span>
                    <input 
                      type="password" 
                      class="form-control" 
                      :class="{ 'is-invalid': errors.password }"
                      id="password" 
                      v-model="password" 
                      placeholder="Create a strong password"
                      autocomplete="new-password"
                    />
                    <div v-if="errors.password" class="invalid-feedback">
                      {{ errors.password }}
                    </div>
                  </div>
                  <small class="form-text text-muted">
                    Must be 8+ characters with uppercase, lowercase, and number
                  </small>
                </div>
                
                <div class="mb-4">
                  <label for="confirmPassword" class="form-label">Confirm Password</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-lock-fill"></i></span>
                    <input 
                      type="password" 
                      class="form-control" 
                      :class="{ 'is-invalid': errors.confirmPassword }"
                      id="confirmPassword" 
                      v-model="confirmPassword" 
                      placeholder="Re-enter your password"
                      autocomplete="new-password"
                    />
                    <div v-if="errors.confirmPassword" class="invalid-feedback">
                      {{ errors.confirmPassword }}
                    </div>
                  </div>
                </div>
                
                <div class="d-grid">
                  <button 
                    type="submit" 
                    class="btn btn-success btn-lg" 
                    :disabled="loading"
                  >
                    <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    {{ loading ? 'Registering...' : 'Register' }}
                  </button>
                </div>
              </form>
            </div>
            <div class="card-footer text-center py-3">
              <p class="mb-0">
                Already have an account? 
                <router-link to="/login" class="text-decoration-none fw-bold">Login here</router-link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  padding: 20px 0;
}

.card {
  backdrop-filter: blur(10px);
}

.card-header {
  border-bottom: none;
}

.card-footer {
  background-color: #f8f9fa;
  border-top: 1px solid #dee2e6;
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

@media (max-width: 576px) {
  .card {
    margin-top: 1rem !important;
  }
  
  .card-body {
    padding: 1.5rem !important;
  }
}
</style>
