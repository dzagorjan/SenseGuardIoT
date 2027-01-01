<script setup>
import {
  ref,
  computed,
  onMounted,
  onUnmounted
} from 'vue'

import { useRoute } from 'vue-router'
import SensorChart from '@/components/SensorChart.vue'

import {
  Thermometer,
  Activity,
  Zap,
  RefreshCw,
  ChartNoAxesCombined
} from 'lucide-vue-next'

import {
  subscribeToUpdates,
  wsConnected
} from '@/services/websocket'

import { useMonitoringStore } from '@/stores/monitoring'

const monitoring = useMonitoringStore()
const route = useRoute()

const selectedDevice = ref(
  typeof route.query.device === 'string'
    ? route.query.device
    : ''
)

const selectedType = ref('')

const selectedSensorId = ref(null)

const selectedSensor = computed(() =>
  monitoring.sensors.find(
    sensor => sensor.id === selectedSensorId.value
  ) || null
)

function openChart(sensor) {
  selectedSensorId.value = sensor.id
}

let refreshTimer = null

let unsubscribe = null

let healthRefreshTimer = null

const sensorConfig = {
  temperature: {
    label: 'Temperatura',
    icon: Thermometer,
    color: 'text-orange-400'
  },
  vibration: {
    label: 'Vibracije',
    icon: Activity,
    color: 'text-blue-400'
  },
  power: {
    label: 'Električna snaga',
    icon: Zap,
    color: 'text-sg-warning'
  }
}

// Filtriranje senzora
const filteredSensors = computed(() =>

  monitoring.sensors.filter(sensor => {

    const deviceMatches =
      !selectedDevice.value ||
      sensor.device_id === selectedDevice.value

    const typeMatches =
      !selectedType.value ||
      sensor.sensor_type === selectedType.value

    return deviceMatches && typeMatches

  })

)

function getDeviceName(deviceId) {

  return monitoring.devices.find(
    device => device.id === deviceId
  )?.name || deviceId

}

function getReading(sensor) {

  return monitoring.latestReadings[sensor.device_id]?.find(
    reading => reading.sensor_id === sensor.id
  )

}

function isFresh(sensor) {

  const reading = getReading(sensor)

  if (!reading) return false

  const age =
    Date.now() -
    new Date(reading.timestamp).getTime()

  return age >= 0 && age <= 15000

}

function formatValue(sensor) {

  const reading = getReading(sensor)

  return reading
    ? Number(reading.value).toFixed(2)
    : '—'

}

function formatDate(sensor) {

  const reading = getReading(sensor)

  return reading
    ? new Date(reading.timestamp).toLocaleString('hr-HR')
    : 'Nema očitanja'

}

onMounted(() => {

  monitoring.fetchDashboard()

  unsubscribe = subscribeToUpdates(() => {
    monitoring.fetchDashboard()
  })

  refreshTimer = setInterval(() => {

    if (!wsConnected.value) {
      monitoring.fetchDashboard()
    }

  }, 5000)

  // Rezervno osvjezavanje i tijekom aktivne veze
  // zbog statusa uredaja i Missing Data anomalija

  healthRefreshTimer = setInterval(() => {

    if (wsConnected.value) {
      monitoring.fetchDashboard()
    }

  }, 15000)

})

onUnmounted(() => {

  clearInterval(refreshTimer)
  clearInterval(healthRefreshTimer)

  unsubscribe?.()

})
</script>

<template>
  <section class="space-y-6">

    <!-- Naslov -->
    <div class="flex items-center justify-between gap-4">

      <div>

        <h1 class="text-2xl font-bold">
          Senzorski podaci
        </h1>

        <p class="text-sm text-sg-muted mt-1">
          Pregled posljednjih senzorskih očitanja
        </p>

      </div>

      <button
        class="bg-sg-card border border-sg-border
               rounded-lg p-3 hover:text-sg-primary"
        :disabled="monitoring.loading"
        aria-label="Osvježi senzore"
        @click="monitoring.fetchDashboard()"
      >
        <RefreshCw
          :size="18"
          :class="{
            'animate-spin': monitoring.loading
          }"
        />
      </button>

    </div>

    <!-- Pogreska -->
    <div
      v-if="monitoring.error"
      class="bg-red-500/10 text-sg-danger
             rounded-lg p-4 text-sm"
    >
      Dohvat podataka nije uspio.
      Prikazani su posljednji dostupni podaci.
      {{ monitoring.error }}
    </div>

    <!-- Filteri -->
    <div
      class="bg-sg-card border border-sg-border
             rounded-xl p-5 grid grid-cols-1
             sm:grid-cols-2 gap-4"
    >

      <div>

        <label
          for="device-filter"
          class="block text-sm text-sg-muted mb-2"
        >
          Industrijski uređaj
        </label>

        <select
          id="device-filter"
          v-model="selectedDevice"
          class="w-full bg-sg-background
                 border border-sg-border
                 rounded-lg p-3 text-sm
                 focus:outline-none focus:border-sg-primary"
        >

          <option value="">
            Svi uređaji
          </option>

          <option
            v-for="device in monitoring.devices"
            :key="device.id"
            :value="device.id"
          >
            {{ device.name }}
          </option>

        </select>

      </div>

      <div>

        <label
          for="sensor-filter"
          class="block text-sm text-sg-muted mb-2"
        >
          Tip senzora
        </label>

        <select
          id="sensor-filter"
          v-model="selectedType"
          class="w-full bg-sg-background
                 border border-sg-border
                 rounded-lg p-3 text-sm
                 focus:outline-none focus:border-sg-primary"
        >

          <option value="">
            Svi senzori
          </option>

          <option value="temperature">
            Temperatura
          </option>

          <option value="vibration">
            Vibracije
          </option>

          <option value="power">
            Električna snaga
          </option>

        </select>

      </div>

    </div>

    <p class="text-sm text-sg-muted">

      Prikazano {{ filteredSensors.length }}
      od {{ monitoring.sensorCount }} senzora

    </p>

    <!-- Povijesni grafikon -->
        <SensorChart
        v-if="selectedSensor"
        :sensor="selectedSensor"
        :device-name="getDeviceName(selectedSensor.device_id)"
        @close="selectedSensorId = null"
        />

    <!-- Senzorske kartice -->
    <div
      class="grid grid-cols-1 sm:grid-cols-2
             xl:grid-cols-3 gap-4"
    >

      <article
        v-for="sensor in filteredSensors"
        :key="sensor.id"
        class="bg-sg-card border border-sg-border
               rounded-xl p-5 space-y-4"
      >

        <div class="flex items-center justify-between">

          <div
            class="bg-sg-background rounded-lg p-3"
            :class="sensorConfig[sensor.sensor_type]?.color"
          >

            <component
              :is="sensorConfig[sensor.sensor_type]?.icon || Activity"
              :size="24"
            />

          </div>

          <div
            class="flex items-center gap-2 text-xs"
            :class="isFresh(sensor)
              ? 'text-sg-success'
              : 'text-sg-danger'"
          >

            <span
              class="w-2 h-2 rounded-full"
              :class="isFresh(sensor)
                ? 'bg-sg-success'
                : 'bg-sg-danger'"
            ></span>

            {{
              isFresh(sensor)
                ? 'Aktivan'
                : 'Nema svježih podataka'
            }}

          </div>

        </div>

        <div>

          <h2 class="font-semibold">

            {{
              sensorConfig[sensor.sensor_type]?.label
              || sensor.sensor_type
            }}

          </h2>

          <p class="text-sm text-sg-muted mt-1">
            {{ getDeviceName(sensor.device_id) }}
          </p>

        </div>

        <div class="flex items-baseline gap-2">

          <p class="text-3xl font-bold tabular-nums">
            {{ formatValue(sensor) }}
          </p>

          <span class="text-sm text-sg-muted">
            {{ sensor.unit }}
          </span>

        </div>

        <div
          class="border-t border-sg-border
                 pt-3 text-xs text-sg-muted"
        >

          <p>Sensor ID: {{ sensor.id }}</p>

          <p class="mt-1">
            Posljednje očitanje: {{ formatDate(sensor) }}
          </p>

        </div>

        <button
        class="w-full flex items-center justify-center
                gap-2 border border-sg-border
                rounded-lg p-2.5 text-sm text-sg-primary
                hover:bg-teal-500/10 transition-colors"
        :class="{
            'bg-teal-500/10 border-sg-primary':
            selectedSensorId === sensor.id
        }"
        @click="openChart(sensor)"
        >

        <ChartNoAxesCombined :size="17" />

        {{
            selectedSensorId === sensor.id
            ? 'Grafikon je otvoren'
            : 'Povijest očitanja'
        }}

        </button>

      </article>

    </div>

    <div
      v-if="!filteredSensors.length"
      class="bg-sg-card border border-sg-border
             rounded-xl p-8 text-center text-sg-muted"
    >
      {{
        monitoring.loading
          ? 'Učitavanje senzora...'
          : 'Nema senzora koji odgovaraju odabranim kriterijima.'
      }}
    </div>

  </section>
</template>