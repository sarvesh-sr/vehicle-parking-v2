<template>
  <div>
    <nav>
      <router-link to="/admin">Dashboard</router-link> | 
      <router-link to="/admin/parking">Parking</router-link> | 
      <router-link to="/admin/users">Users</router-link> | 
      <router-link to="/admin/bookings">Bookings</router-link> | 
      <router-link to="/admin/profile">Profile</router-link> | 
      <button @click="handleLogout">Logout</button>
    </nav>
    
    <h1>User Management</h1>
    
    <table>
      <thead>
        <tr>
          <th>S.No.</th>
          <th>Name</th>
          <th>Email</th>
          <th>Mobile</th>
          <th>Vehicle Number</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(user, index) in users" :key="user.id">
          <td>{{ index + 1 }}</td>
          <td>{{ user.name }}</td>
          <td>{{ user.email }}</td>
          <td>{{ user.mobile }}</td>
          <td>{{ user.vehicle_number }}</td>
          <td class="actions">
            <router-link :to="`/admin/users/${user.id}/edit`">Edit</router-link>
            <button @click="deleteUser(user.id)" class="dlt-button">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import api from '@/api';
import { useRouter } from 'vue-router';

export default {
  setup() {
    const router = useRouter();
    
    const handleLogout = () => {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      router.push('/login');
    };
    
    return { router, handleLogout };
  },
  
  data() {
    return {
      users: []
    };
  },
  
  mounted() {
    this.fetchUsers();
  },
  
  methods: {
    async fetchUsers() {
      try {
        const response = await api.get('/users');
        this.users = response.data;
      } catch (error) {
        console.error('Failed to fetch users');
      }
    },
    
    async deleteUser(id) {
      if (confirm('Are you sure you want to delete this user?')) {
        try {
          await api.delete(`/users/${id}`);
          this.fetchUsers();
        } catch (error) {
          console.error('Failed to delete user');
        }
      }
    }
  }
};
</script>

<style scoped>
table {
  width: 100%;
  border-collapse: collapse;
  border: 3px solid black;
}

th, td {
  border: 1px solid black;
  padding: 8px;
  text-align: center;
}

.actions {
  display: flex;
  justify-content: space-evenly;
  align-items: center;
}

.dlt-button {
  color: red;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
}
</style>
