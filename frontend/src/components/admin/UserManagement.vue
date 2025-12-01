<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '../../services/api';

const router = useRouter();
const users = ref([]);
const loading = ref(true);

const handleLogout = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  router.push('/login');
};

const fetchUsers = async () => {
  try {
    loading.value = true;
    const response = await api.get('/users');
    users.value = response.data;
  } catch (error) {
    console.error('Failed to fetch users');
  } finally {
    loading.value = false;
  }
};

const deleteUser = async (id) => {
  if (confirm('Are you sure you want to delete this user?')) {
    try {
      await api.delete(`/users/${id}`);
      await fetchUsers();
    } catch (error) {
      console.error('Failed to delete user');
    }
  }
};

onMounted(() => {
  fetchUsers();
});
</script>

<template>
  <div class="user-management-container">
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
              <router-link to="/admin/users" class="nav-link active">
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
        <div class="card-header bg-primary text-white">
          <h3 class="mb-0"><i class="bi bi-people-fill me-2"></i>User Management</h3>
        </div>
        <div class="card-body p-0">
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary" role="status">
              <span class="visually-hidden">Loading...</span>
            </div>
          </div>
          
          <div v-else>
            <div v-if="users.length > 0" class="table-responsive">
              <table class="table table-hover table-striped mb-0">
                <thead class="table-dark">
                  <tr>
                    <th class="text-center">#</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th class="d-none d-md-table-cell">Mobile</th>
                    <th class="d-none d-lg-table-cell">Vehicle Number</th>
                    <th class="text-center">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(user, index) in users" :key="user.id">
                    <td class="text-center">{{ index + 1 }}</td>
                    <td><strong>{{ user.name }}</strong></td>
                    <td>{{ user.email }}</td>
                    <td class="d-none d-md-table-cell">{{ user.mobile || '-' }}</td>
                    <td class="d-none d-lg-table-cell text-uppercase">{{ user.vehicle_number || '-' }}</td>
                    <td class="text-center">
                      <div class="btn-group" role="group">
                        <router-link :to="`/admin/users/${user.id}/edit`" class="btn btn-sm btn-outline-primary">
                          <i class="bi bi-pencil-square me-1"></i>Edit
                        </router-link>
                        <button @click="deleteUser(user.id)" class="btn btn-sm btn-outline-danger">
                          <i class="bi bi-trash me-1"></i>Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            
            <div v-else class="text-center py-5">
              <i class="bi bi-inbox text-muted" style="font-size: 4rem;"></i>
              <p class="text-muted mt-3 mb-0">No users found.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.user-management-container {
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
  
  .btn-group {
    flex-direction: column;
  }
  
  .btn-group .btn {
    margin-bottom: 0.25rem;
  }
}
</style>
