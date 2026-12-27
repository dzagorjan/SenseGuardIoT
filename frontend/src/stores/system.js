import { defineStore } from 'pinia'
import { api } from '@/services/api'

export const useSystemStore = defineStore('system', {

  state: () => ({
    backendOnline: false,
    databaseOnline: false,
    loading: false,
    lastChecked: null,
    error: null
  }),

  getters: {

    systemOnline: (state) =>
      state.backendOnline &&
      state.databaseOnline

  },

  actions: {

    async checkHealth() {

      if (this.loading) return

      this.loading = true
      this.error = null

      try {

        const health = await api.getHealth()

        this.backendOnline =
          health.status === 'healthy'

        this.databaseOnline =
          health.database === 'connected'

      } catch (error) {

        this.backendOnline = false
        this.databaseOnline = false
        this.error = error.message

      } finally {

        this.lastChecked =
          new Date().toISOString()

        this.loading = false
      }
    }
  }
})