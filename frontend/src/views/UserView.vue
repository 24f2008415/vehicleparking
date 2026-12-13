
<template>
  <div>
    <div v-if="!isloggedIN">

      <UserLogin v-if="!isRegistered" @login-success="handleLoginSuccess" @register-sucess="isRegistered=true"/>

      <UserRegister v-else @registration-success="handleRegistration" @loggedIn-success="isRegistered=false" />

    </div>

    <div v-else>
      <UserDash />
    </div>
  </div>
</template>

<script>
import UserLogin from '@/components/UserLogin.vue'
import UserRegister from '@/components/UserRegister.vue'
import UserDash from '@/components/UserDash.vue'

export default {
  name: 'UserView',

  components: {
    UserLogin,
    UserRegister,
    UserDash
  },

  data() {
    return {
      isloggedIN: false,
      isRegistered: false
    }
  },

  methods: {
    handleLoginSuccess() {
      this.isloggedIN = true
    },
    handleRegistration(){
        this.isRegistered=false,
        this.isLoggedIN = false
    },
  }
}
</script>
