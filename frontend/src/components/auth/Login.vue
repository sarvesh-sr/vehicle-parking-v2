<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../../services/api';
import { validateEmail, validateRequired } from '../../utils/validation';

const email = ref('');
const password = ref('');
const error = ref('');
const loading = ref(false);
const errors = ref({});
const router = useRouter();

const validateForm = () => {
  errors.value = {};
  
  const emailValidation = validateEmail(email.value);
  if (!emailValidation.valid) {
    errors.value.email = emailValidation.message;
  }
  
  const passwordValidation = validateRequired(password.value, 'Password');
  if (!passwordValidation.valid) {
    errors.value.password = passwordValidation.message;
  }
  
  return Object.keys(errors.value).length === 0;
};

const handleLogin = async () => {
  error.value = '';
  
  if (!validateForm()) {
    return;
  }
  
  loading.value = true;
  
  try {
    const response = await apiClient.post('/login', {
      email: email.value,
      password: password.value
    });
    
    localStorage.setItem('token', response.data.access_token);
    localStorage.setItem('role', response.data.role);
    
    if (response.data.role === 'admin') {
      router.push('/admin');
    } else {
      router.push('/user');
    }
  } catch (err) {
    error.value = err.response?.data?.message || 'Login failed';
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
            <div class="card-header bg-primary text-white text-center py-4">
              <h2 class="mb-0">
                <i class="bi bi-car-front-fill me-2"></i>Login
              </h2>
            </div>
            <div class="card-body p-4">
              <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
                <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
                <button type="button" class="btn-close" @click="error = ''" aria-label="Close"></button>
              </div>
              
              <form @submit.prevent="handleLogin">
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
                
                <div class="mb-4">
                  <label for="password" class="form-label">Password</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-lock-fill"></i></span>
                    <input 
                      type="password" 
                      class="form-control" 
                      :class="{ 'is-invalid': errors.password }"
                      id="password" 
                      v-model="password" 
                      placeholder="Enter your password"
                      autocomplete="current-password"
                    />
                    <div v-if="errors.password" class="invalid-feedback">
                      {{ errors.password }}
                    </div>
                  </div>
                </div>
                
                <div class="d-grid">
                  <button 
                    type="submit" 
                    class="btn btn-primary btn-lg" 
                    :disabled="loading"
                  >
                    <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    {{ loading ? 'Logging in...' : 'Login' }}
                  </button>
                </div>
              </form>
            </div>
            <div class="card-footer text-center py-3">
              <p class="mb-0">
                Don't have an account? 
                <router-link to="/register" class="text-decoration-none fw-bold">Register here</router-link>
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
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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