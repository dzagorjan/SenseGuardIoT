import {
  createRouter,
  createWebHistory
} from 'vue-router'

import DashboardView from '@/views/DashboardView.vue'
import DevicesView from '@/views/DevicesView.vue'
import SensorsView from '@/views/SensorsView.vue'
import AlertsView from '@/views/AlertsView.vue'
import SimulationView from '@/views/SimulationView.vue'
import SettingsView from '@/views/SettingsView.vue'

const router = createRouter({

  history: createWebHistory(
    import.meta.env.BASE_URL
  ),

  routes: [

    {
      path: '/',
      name: 'dashboard',
      component: DashboardView,
      meta: {
        title: 'Dashboard'
      }
    },

    {
      path: '/devices',
      name: 'devices',
      component: DevicesView,
      meta: {
        title: 'Uređaji'
      }
    },

    {
      path: '/sensors',
      name: 'sensors',
      component: SensorsView,
      meta: {
        title: 'Senzori'
      }
    },

    {
      path: '/alerts',
      name: 'alerts',
      component: AlertsView,
      meta: {
        title: 'Upozorenja'
      }
    },

    {
      path: '/simulation',
      name: 'simulation',
      component: SimulationView,
      meta: {
        title: 'Simulacija'
      }
    },

    {
      path: '/settings',
      name: 'settings',
      component: SettingsView,
      meta: {
        title: 'Postavke'
      }
    },

    {
      path: '/:pathMatch(.*)*',
      redirect: '/'
    }

  ],

  scrollBehavior() {
    return { top: 0 }
  }

})

router.afterEach((to) => {

  document.title =
    `${to.meta.title || 'Dashboard'} | SenseGuard IoT`

})

export default router