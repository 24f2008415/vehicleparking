<template>
    <div>
        <h1>Admin Dashboard</h1>
        <button @click="logout()">Log Out</button>
    <nav>
        <button @click="">View Lots Details</button>
        <button @click="">User Details</button>
    </nav>
    <div></div>
    <main>
        <AdminLots v-if="activeTab === 'lots'" />
        <AdminUser v-if="activeTab ==='users'" />
    </main>

    </div>
</template>


<script>
import AdminLots from './AdminLots.vue'
import AdminUsers from './AdminUser.vue'

export default {
    name: "AdminDashboard", 
    components: {
        AdminLots, 
        AdminUsers
    }, 
    data() {
        return {
            activeTab: 'lots',
        }
    }, 
    methods: {
        logout(){
            localStorage.removeItem('admin_token'); 
            localStorage.clear(); 
            this.$router.push("/")
            this.$emit('logout');
        }
    }
}
</script>