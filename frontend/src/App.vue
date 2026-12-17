<template>
  <nav>
    <RouterLink to="/">Home</RouterLink> |
    <RouterLink to="/admin">Admin</RouterLink> |
    <RouterLink to="/user">User</RouterLink>
  </nav>

  <RouterView />
</template>

<script>
import { RouterLink, RouterView } from 'vue-router'

export default {
  name: 'App',
  components: {
    RouterLink,
    RouterView,
  },
}
</script>
