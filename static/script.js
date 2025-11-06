import home from './components/home.js'
import login from './components/login.js'
import register from './components/register.js'
import navbar from './components/navbar.js'
import footer from './components/footer.js'
import admindashboard from './components/admin_dashboard.js'
import userdashboard from './components/user_dashboard.js'
import adminmanageusers from './components/manage_users_by_admin.js'
import userReservations from './components/user_reservations.js'
import searchResults from './components/searchresults.js'
import adminSummary from './components/admin_summary.js'
import userSummary from './components/user_summary.js'

const routes = [
    {path: '/', component: home},
    {path: '/login', component: login},
    {path: '/register', component: register},
    {path: '/admindashboard', component: admindashboard},
    {path: '/dashboard', component: userdashboard},
    {path: '/manageusers', component: adminmanageusers},
    {path: '/user/reservations', component: userReservations},
    {path: '/searchresults', component: searchResults},
    {path: '/admin/summary', component: adminSummary},
    {path: '/user/summary', component: userSummary}
]

const router = new VueRouter({
    routes
})

const app = new Vue({
    el: "#app", 
    router,

    template: `
    <div class="container-fluid p-0">
      <nav-bar v-if="!hideNavAndFooter"></nav-bar>  
      <router-view></router-view>  
      <foot v-if="!hideNavAndFooter"></foot>
    </div>
    `,
    data: {
        section: "Frontend"
    },
    computed: {
        hideNavAndFooter() {
          return this.$route.path === '/' || this.$route.path === '/login' || this.$route.path === '/register';
        }
    },
    components: {
        "nav-bar": navbar,
        "foot": footer
    }
})
