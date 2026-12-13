
<template>
  <div>
    <form @submit.prevent="loggedIn">
      <div>
        <label for="username">Username</label>
        <input type="text" id="username" v-model="name" required />
      </div>

      <div>
        <label for="password">Password</label>
        <input type="password" id="password" v-model="pass" required />
      </div>

      <div>
        <button type="submit">Login</button>
      </div>
    </form>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'AdminLogin',

  data() {
    return {
      name: '',
      pass: ''
    };
  },

  methods: {
    async loggedIn() {
      try {
        const response = await axios.post(
          'http://localhost:5000/api/login',
          {
            username: this.name,
            password: this.pass
          }
        );

        console.log("Login successful", response.data);

        localStorage.setItem(
          'admin_token',
          response.data.access_token
        );

        this.$emit('login-success');

      } catch (error) {
        console.error("Error logging in:", error);
        alert("Invalid username or password");
      }
    }
  }
};
</script>
