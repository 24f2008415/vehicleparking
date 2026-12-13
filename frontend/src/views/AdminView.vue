<template>
    <div>
        admin
        <div v-if="!isloggedin">
            <AdminLogin @login-success="handleLoginSuccess"/>
        </div>

        <div v-else>
            <AdminDashboard/>
        </div>


    </div>
<AdminLogin />

<UserLogin />
</template>

<script>
import AdminLogin from '@/components/AdminLogin.vue'
import AdminDashboard from '@/components/AdminDashboard.vue'

export default {
    name: 'AdminView', 

    components: {
        AdminLogin, 
        AdminDashboard
    }, 

    data() {
        return {
            isloggedin: false,
        }
    },

    methods: {
        handleLoginSuccess() {
            this.isloggedin = true;
        }
    }
}
</script>



<!-- 
step 1 : first import component in script of views  and in the export default add that name
step 2 : then in templates of that views page add the card or add the component e.g: <AdminLogin></AdminLogin> 
-->