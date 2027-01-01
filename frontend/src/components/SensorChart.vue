<script setup>
import {
  ref,
  computed,
  watch,
  onMounted,
  onUnmounted
} from 'vue'

import { Line } from 'vue-chartjs'

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'

import {
  RefreshCw,
  X
} from 'lucide-vue-next'

import {
  subscribeToUpdates,
  wsConnected
} from '@/services/websocket'

import { api } from '@/services/api'

// Registracija Chart.js modula
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const props = defineProps({
  sensor: {
    type: Object,
    required: true
  },
  deviceName: {
    type: String,
    required: true
  }
})

defineEmits(['close'])

const readings = ref([])
const limit = ref(50)
const loading = ref(false)
const error = ref(null)
const lastUpdated = ref(null)

let refreshTimer = null
let requestId = 0

let unsubscribe = null

const sensorConfig = {
  temperature: {
    label: 'Temperatura',
    color: '#fb923c'
  },
  vibration: {
    label: 'Vibracije',
    color: '#60a5fa'
  },
  power: {
    label: 'Električna snaga',
    color: '#fbbf24'
  }
}

const config = computed(() =>
  sensorConfig[props.sensor.sensor_type] || {
    label: props.sensor.sensor_type,
    color: '#2dd4bf'
  }
)

// Dohvat povijesnih ocitanja
async function fetchReadings() {

  const currentRequest = ++requestId

  loading.value = true
  error.value = null

  try {

    const result = await api.getReadings(
      props.sensor.id,
      limit.value
    )

    // Ignoriranje zastarjelih zahtjeva
    if (currentRequest !== requestId) return

    readings.value = result
    lastUpdated.value = new Date()

  } catch (err) {

    if (currentRequest !== requestId) return

    error.value = err.message

  } finally {

    if (currentRequest === requestId) {
      loading.value = false
    }

  }
}

// Statistika ocitanja
const statistics = computed(() => {

  if (!readings.value.length) {
    return {
      min: '—',
      max: '—',
      avg: '—'
    }
  }

  const values = readings.value.map(
    reading => Number(reading.value)
  )

  const sum = values.reduce(
    (total, value) => total + value,
    0
  )

  return {
    min: Math.min(...values).toFixed(2),
    max: Math.max(...values).toFixed(2),
    avg: (sum / values.length).toFixed(2)
  }

})

// Podaci grafikona
const chartData = computed(() => ({

  labels: readings.value.map(reading =>
    new Date(reading.timestamp)
      .toLocaleTimeString('hr-HR')
  ),

  datasets: [
    {
      label: `${config.value.label} (${props.sensor.unit})`,

      data: readings.value.map(
        reading => reading.value
      ),

      borderColor: config.value.color,
      backgroundColor: `${config.value.color}18`,

      borderWidth: 2,
      pointRadius: 2,
      pointHoverRadius: 5,

      fill: true,
      tension: 0
    }
  ]

}))

// Konfiguracija grafikona
const chartOptions = computed(() => ({

  responsive: true,
  maintainAspectRatio: false,
  animation: false,

  interaction: {
    mode: 'index',
    intersect: false
  },

  plugins: {

    legend: {
      labels: {
        color: '#cbd5e1'
      }
    },

    tooltip: {

      callbacks: {

        title(items) {

          const index = items[0]?.dataIndex
          const reading = readings.value[index]

          return reading
            ? new Date(reading.timestamp)
                .toLocaleString('hr-HR')
            : ''

        },

        label(context) {
          return `${context.parsed.y.toFixed(2)} ${props.sensor.unit}`
        }

      }

    }

  },

  scales: {

    x: {
      ticks: {
        color: '#94a3b8',
        maxTicksLimit: 8
      },
      grid: {
        color: '#334155'
      }
    },

    y: {
      ticks: {
        color: '#94a3b8'
      },
      grid: {
        color: '#334155'
      },
      title: {
        display: true,
        text: props.sensor.unit,
        color: '#94a3b8'
      }
    }

  }

}))

// Promjena senzora ili broja ocitanja
watch(
  [() => props.sensor.id, limit],
  () => {
    readings.value = []
    lastUpdated.value = null
    fetchReadings()
  }
)

// Automatsko osvjezavanje
onMounted(() => {

  fetchReadings()

  unsubscribe = subscribeToUpdates(() => {

    if (!loading.value) {
      fetchReadings()
    }

  })

  refreshTimer = setInterval(() => {

    if (!wsConnected.value && !loading.value) {
      fetchReadings()
    }

  }, 5000)

})

onUnmounted(() => {

  clearInterval(refreshTimer)

  unsubscribe?.()

  requestId++

})
</script>

<template>
  <section
    class="bg-sg-card border border-sg-border
           rounded-xl p-5 space-y-5"
  >

    <!-- Zaglavlje -->
    <div
      class="flex flex-col sm:flex-row
             sm:items-center justify-between gap-4"
    >

      <div>

        <h2 class="text-lg font-semibold">
          Povijest senzorskih očitanja
        </h2>

        <p class="text-sm text-sg-muted mt-1">
          {{ deviceName }} · {{ config.label }}
        </p>

      </div>

      <div class="flex items-center gap-2">

        <select
          v-model.number="limit"
          aria-label="Broj očitanja"
          class="bg-sg-background border
                 border-sg-border rounded-lg
                 p-2.5 text-sm"
        >
          <option :value="20">20 očitanja</option>
          <option :value="50">50 očitanja</option>
          <option :value="100">100 očitanja</option>
          <option :value="200">200 očitanja</option>
        </select>

        <button
          class="p-3 bg-sg-background rounded-lg
                 hover:text-sg-primary"
          :disabled="loading"
          aria-label="Osvježi grafikon"
          @click="fetchReadings"
        >

          <RefreshCw
            :size="18"
            :class="{ 'animate-spin': loading }"
          />

        </button>

        <button
          class="p-3 bg-sg-background rounded-lg
                 hover:text-sg-danger"
          aria-label="Zatvori grafikon"
          @click="$emit('close')"
        >
          <X :size="18" />
        </button>

      </div>

    </div>

    <!-- Pogreska -->
    <div
      v-if="error"
      class="bg-red-500/10 text-sg-danger
             rounded-lg p-3 text-sm"
    >
      Dohvat povijesnih podataka nije uspio.
      {{ error }}
    </div>

    <!-- Statistika -->
    <div class="grid grid-cols-3 gap-3">

      <div class="bg-sg-background rounded-lg p-4">

        <p class="text-xs text-sg-muted">
          Minimum
        </p>

        <p class="text-lg font-bold mt-1">
          {{ statistics.min }}
        </p>

        <span class="text-xs text-sg-muted">
          {{ sensor.unit }}
        </span>

      </div>

      <div class="bg-sg-background rounded-lg p-4">

        <p class="text-xs text-sg-muted">
          Prosjek
        </p>

        <p class="text-lg font-bold mt-1 text-sg-primary">
          {{ statistics.avg }}
        </p>

        <span class="text-xs text-sg-muted">
          {{ sensor.unit }}
        </span>

      </div>

      <div class="bg-sg-background rounded-lg p-4">

        <p class="text-xs text-sg-muted">
          Maksimum
        </p>

        <p class="text-lg font-bold mt-1">
          {{ statistics.max }}
        </p>

        <span class="text-xs text-sg-muted">
          {{ sensor.unit }}
        </span>

      </div>

    </div>

    <!-- Grafikon -->
    <div
      v-if="readings.length"
      class="relative h-80"
    >

      <Line
        :data="chartData"
        :options="chartOptions"
      />

    </div>

    <div
      v-else
      class="h-80 flex items-center justify-center
             text-sm text-sg-muted"
    >
      {{
        loading
          ? 'Učitavanje povijesnih podataka...'
          : 'Nema dostupnih očitanja.'
      }}
    </div>

    <!-- Informacije -->
    <div
      class="flex flex-wrap justify-between gap-2
             text-xs text-sg-muted"
    >

      <span>
        Prikazano {{ readings.length }} očitanja
      </span>

      <span>
        Posljednje osvježavanje:
        {{
          lastUpdated
            ? lastUpdated.toLocaleTimeString('hr-HR')
            : '—'
        }}
      </span>

    </div>

  </section>
</template>