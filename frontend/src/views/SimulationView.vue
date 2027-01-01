<script setup>
import { ref, computed, watch, onMounted } from 'vue'

import {
  Activity,
  TrendingUp,
  Minus,
  AudioWaveform,
  WifiOff,
  ChartNoAxesCombined,
  Play,
  CheckCircle,
  TriangleAlert
} from 'lucide-vue-next'

import { api } from '@/services/api'
import { useMonitoringStore } from '@/stores/monitoring'

const monitoring = useMonitoringStore()

const selectedDevice = ref('')
const selectedSensor = ref('')
const selectedAnomaly = ref('spike')
const duration = ref(6)

const sending = ref(false)
const error = ref(null)
const success = ref(null)
const history = ref([])

const sensorLabels = {
  temperature: 'Temperatura',
  vibration: 'Vibracije',
  power: 'Električna snaga'
}

const anomalies = [
  {
    id: 'spike',
    name: 'Spike',
    description: 'Nagli skok senzorske vrijednosti.',
    icon: Activity
  },
  {
    id: 'drift',
    name: 'Drift',
    description: 'Postupno odstupanje vrijednosti.',
    icon: TrendingUp
  },
  {
    id: 'flatline',
    name: 'Flatline',
    description: 'Kontinuirano slanje iste vrijednosti.',
    icon: Minus
  },
  {
    id: 'noise',
    name: 'Noise',
    description: 'Nasumične oscilacije vrijednosti.',
    icon: AudioWaveform
  },
  {
    id: 'missing_data',
    name: 'Missing Data',
    description: 'Privremeni prekid slanja podataka.',
    icon: WifiOff
  },
  {
    id: 'level_shift',
    name: 'Level Shift',
    description: 'Prijelaz na novu razinu vrijednosti.',
    icon: ChartNoAxesCombined
  }
]

const availableSensors = computed(() =>
  monitoring.sensors.filter(
    sensor => sensor.device_id === selectedDevice.value
  )
)

const effectiveDuration = computed(() =>
  selectedAnomaly.value === 'spike'
    ? 1
    : duration.value
)

const selectedDeviceName = computed(() =>
  monitoring.devices.find(
    device => device.id === selectedDevice.value
  )?.name || '—'
)

const selectedAnomalyName = computed(() =>
  anomalies.find(
    anomaly => anomaly.id === selectedAnomaly.value
  )?.name
)

const canSubmit = computed(() =>
  selectedDevice.value &&
  selectedSensor.value &&
  !sending.value &&
  Number.isInteger(effectiveDuration.value) &&
  effectiveDuration.value >= 1 &&
  effectiveDuration.value <= 60
)

watch(availableSensors, sensors => {
  if (!sensors.some(
    sensor => sensor.sensor_type === selectedSensor.value
  )) {
    selectedSensor.value = sensors[0]?.sensor_type || ''
  }
})

async function activateAnomaly() {
  if (!canSubmit.value) return

  sending.value = true
  error.value = null
  success.value = null

  const command = {
    device_id: selectedDevice.value,
    sensor_type: selectedSensor.value,
    anomaly_type: selectedAnomaly.value,
    duration: effectiveDuration.value
  }

  const entry = {
    device: selectedDeviceName.value,
    sensor: sensorLabels[command.sensor_type],
    anomaly: selectedAnomalyName.value,
    duration: command.duration
  }

  try {
    await api.activateAnomaly(command)

    success.value = 'MQTT naredba uspješno je poslana.'

    history.value.unshift({
      ...entry,
      timestamp: new Date().toLocaleString('hr-HR')
    })

    history.value = history.value.slice(0, 10)

  } catch (err) {
    error.value = `Slanje naredbe nije uspjelo: ${err.message}`
  } finally {
    sending.value = false
  }
}

onMounted(async () => {
  await monitoring.fetchDashboard()

  selectedDevice.value =
    monitoring.devices[0]?.id || ''
})
</script>

<template>
  <section class="space-y-6">

    <div>
      <h1 class="text-2xl font-bold">
        Simulacija anomalija
      </h1>
      <p class="text-sm text-sg-muted mt-1">
        Ručno generiranje nepravilnosti u radu uređaja
      </p>
    </div>

    <div
      v-if="monitoring.error || error"
      class="bg-red-500/10 text-sg-danger rounded-lg p-4 text-sm"
    >
      {{ error || monitoring.error }}
    </div>

    <div
      v-if="success"
      class="flex items-center gap-3 bg-emerald-500/10
             text-sg-success rounded-lg p-4 text-sm"
    >
      <CheckCircle :size="20" />
      {{ success }}
    </div>

    <form
      class="bg-sg-card border border-sg-border
             rounded-xl p-5 space-y-6"
      @submit.prevent="activateAnomaly"
    >

      <h2 class="font-semibold">
        Konfiguracija simulacije
      </h2>

      <!-- Odabir uredaja i senzora -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">

        <div>
          <label for="simulation-device"
                 class="block text-sm text-sg-muted mb-2">
            Industrijski uređaj
          </label>

          <select
            id="simulation-device"
            v-model="selectedDevice"
            :disabled="sending"
            class="w-full bg-sg-background border
                   border-sg-border rounded-lg p-3"
          >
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
          <label for="simulation-sensor"
                 class="block text-sm text-sg-muted mb-2">
            Tip senzora
          </label>

          <select
            id="simulation-sensor"
            v-model="selectedSensor"
            :disabled="sending"
            class="w-full bg-sg-background border
                   border-sg-border rounded-lg p-3"
          >
            <option
              v-for="sensor in availableSensors"
              :key="sensor.id"
              :value="sensor.sensor_type"
            >
              {{ sensorLabels[sensor.sensor_type] }}
            </option>
          </select>
        </div>

      </div>

      <!-- Vrste anomalija -->
      <div class="space-y-3">

        <p class="text-sm text-sg-muted">
          Odaberi vrstu anomalije
        </p>

        <div class="grid grid-cols-1 sm:grid-cols-2
                    xl:grid-cols-3 gap-3">

          <button
            v-for="anomaly in anomalies"
            :key="anomaly.id"
            type="button"
            :disabled="sending"
            :aria-pressed="selectedAnomaly === anomaly.id"
            class="border rounded-lg p-4 text-left
                   space-y-2 transition-colors"
            :class="selectedAnomaly === anomaly.id
              ? 'border-sg-primary bg-teal-500/10'
              : 'border-sg-border bg-sg-background'"
            @click="selectedAnomaly = anomaly.id"
          >
            <div class="flex items-center gap-2">
              <component
                :is="anomaly.icon"
                :size="20"
                class="text-sg-primary"
              />

              <span class="font-medium">
                {{ anomaly.name }}
              </span>
            </div>

            <p class="text-xs text-sg-muted">
              {{ anomaly.description }}
            </p>
          </button>

        </div>
      </div>

      <!-- Trajanje -->
      <div v-if="selectedAnomaly !== 'spike'">

        <label for="simulation-duration"
               class="block text-sm text-sg-muted mb-2">
          Trajanje anomalije (1–60 ciklusa)
        </label>

        <input
          id="simulation-duration"
          v-model.number="duration"
          type="number"
          min="1"
          max="60"
          step="1"
          required
          :disabled="sending"
          class="w-full sm:w-48 bg-sg-background
                 border border-sg-border rounded-lg p-3"
        />

        <p class="text-xs text-sg-muted mt-2">
          Približno {{ effectiveDuration * 5 }} sekundi
        </p>

      </div>

      <div
        v-if="selectedAnomaly === 'missing_data' && duration < 5"
        class="flex items-center gap-2 text-sm text-sg-warning"
      >
        <TriangleAlert :size="18" />
        Za pouzdaniji test Missing Data anomalije
        preporučuje se najmanje 5 ciklusa.
      </div>

      <!-- Sazetak -->
      <div class="bg-sg-background rounded-lg p-4 space-y-2">

        <p class="text-xs text-sg-muted">
          Odabrana simulacija
        </p>

        <p class="font-medium">
          {{ selectedDeviceName }} ·
          {{ sensorLabels[selectedSensor] || '—' }}
        </p>

        <p class="text-sm text-sg-warning">
          {{ selectedAnomalyName }} ·
          {{ effectiveDuration }} ciklusa
          ({{ effectiveDuration * 5 }} s)
        </p>

      </div>

      <button
        type="submit"
        :disabled="!canSubmit"
        class="w-full flex items-center justify-center
               gap-2 bg-teal-600 hover:bg-teal-500
               text-white font-medium rounded-lg p-3"
      >
        <Play :size="18" />

        {{
          sending
            ? 'Slanje naredbe...'
            : 'Aktiviraj anomaliju'
        }}
      </button>

    </form>

    <!-- Povijest poslanih naredbi -->
    <div class="bg-sg-card border border-sg-border
                rounded-xl p-5 space-y-4">

      <h2 class="font-semibold">
        Posljednje poslane naredbe
      </h2>

      <p v-if="!history.length"
         class="text-sm text-sg-muted">
        Još nema poslanih naredbi.
      </p>

      <div
        v-for="(entry, index) in history"
        :key="index"
        class="flex flex-wrap items-center justify-between
               gap-3 bg-sg-background rounded-lg p-4"
      >
        <div class="flex items-center gap-3">

          <CheckCircle
            :size="20"
            class="text-sg-success"
          />

          <div>
            <p class="text-sm font-medium">
              {{ entry.device }} · {{ entry.anomaly }}
            </p>

            <p class="text-xs text-sg-muted mt-1">
              {{ entry.sensor }} ·
              {{ entry.duration }} ciklusa
            </p>
          </div>

        </div>

        <div class="text-right">
          <p class="text-xs text-sg-success">Poslano</p>
          <p class="text-xs text-sg-muted mt-1">
            {{ entry.timestamp }}
          </p>
        </div>

      </div>

    </div>

  </section>
</template>