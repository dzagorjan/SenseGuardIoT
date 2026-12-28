import { defineStore } from 'pinia'
import { api } from '@/services/api'

export const useMonitoringStore = defineStore('monitoring', {

  state: () => ({
    devices: [],
    sensors: [],
    latestReadings: {},
    alerts: [],

    summary: {
      total: 0,
      active: 0,
      resolved: 0,
      critical: 0,
      warning: 0,
      by_type: {}
    },

    loading: false,
    error: null,
    lastUpdated: null
  }),

  getters: {

    deviceCount: (state) =>
      state.devices.length,

    sensorCount: (state) =>
      state.sensors.length,

    activeAlerts: (state) =>
      state.summary.active,

    criticalAlerts: (state) =>
      state.summary.critical

  },

  actions: {

    async fetchDashboard() {

      if (this.loading) return

      this.loading = true
      this.error = null

      try {

        // Dohvat osnovnih podataka
        const [devices, summary, alerts] =
          await Promise.all([
            api.getDevices(),
            api.getAlertSummary(),
            api.getAlerts({ limit: 5 })
          ])

        // Dohvat senzora i posljednjih ocitanja
        const deviceData = await Promise.all(

          devices.map(async (device) => {

            const [sensors, readings] =
              await Promise.all([
                api.getSensors(device.id),
                api.getLatestReadings(device.id)
              ])

            return {
              deviceId: device.id,
              sensors,
              readings
            }
          })

        )

        // Azuriranje stanja
        this.devices = devices
        this.summary = summary
        this.alerts = alerts

        this.sensors = deviceData.flatMap(
          item => item.sensors
        )

        this.latestReadings = Object.fromEntries(

          deviceData.map(item => [
            item.deviceId,
            item.readings
          ])

        )

        this.lastUpdated = new Date().toISOString()

      } catch (error) {

        this.error = error.message

      } finally {

        this.loading = false

      }
    }
  }
})