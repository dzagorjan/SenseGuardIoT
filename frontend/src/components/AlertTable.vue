<script setup>
import { ref } from 'vue'

import {
  Eye,
  CheckCircle,
  X
} from 'lucide-vue-next'

defineProps({
  alerts: {
    type: Array,
    required: true
  },
  resolvingId: {
    type: Number,
    default: null
  }
})

const emit = defineEmits(['resolve'])

const selectedAlert = ref(null)

const sensorLabels = {
  temperature: 'Temperatura',
  vibration: 'Vibracije',
  power: 'Električna snaga'
}

function formatLabel(value) {
  return value
    .replaceAll('_', ' ')
    .replace(/\b\w/g, char => char.toUpperCase())
}

function formatDate(value) {
  return value
    ? new Date(value).toLocaleString('hr-HR')
    : '—'
}

function formatValue(alert) {
  return alert.value === null
    ? '—'
    : `${Number(alert.value).toFixed(2)} ${alert.unit}`
}

function resolveAlert(alert) {

  const confirmed = window.confirm(
    `Želiš li zatvoriti upozorenje #${alert.id}?`
  )

  if (confirmed) {
    emit('resolve', alert.id)
  }
}
</script>

<template>
  <div
    class="bg-sg-card border border-sg-border
           rounded-xl overflow-hidden"
  >

    <div class="overflow-x-auto">

      <table class="w-full text-sm text-left">

        <thead
          class="bg-sg-background text-sg-muted
                 text-xs"
        >
          <tr>
            <th class="p-4">ID</th>
            <th class="p-4">Uređaj / Senzor</th>
            <th class="p-4">Anomalija</th>
            <th class="p-4">Vrijednost</th>
            <th class="p-4">Ozbiljnost</th>
            <th class="p-4">Vrijeme</th>
            <th class="p-4">Status</th>
            <th class="p-4">Akcije</th>
          </tr>
        </thead>

        <tbody>

          <tr
            v-for="alert in alerts"
            :key="alert.id"
            class="border-t border-sg-border
                   hover:bg-sg-background/50"
          >

            <td class="p-4 text-sg-muted">
              #{{ alert.id }}
            </td>

            <td class="p-4">

              <p class="font-medium whitespace-nowrap">
                {{ alert.device_name }}
              </p>

              <p class="text-xs text-sg-muted mt-1">
                {{
                  sensorLabels[alert.sensor_type]
                  || alert.sensor_type
                }}
              </p>

            </td>

            <td class="p-4 whitespace-nowrap">
              {{ formatLabel(alert.anomaly_type) }}
            </td>

            <td class="p-4 whitespace-nowrap">
              {{ formatValue(alert) }}
            </td>

            <td class="p-4">

              <span
                class="px-2 py-1 rounded-md
                       text-xs font-medium"
                :class="alert.severity === 'critical'
                  ? 'bg-red-500/10 text-sg-danger'
                  : 'bg-amber-500/10 text-sg-warning'"
              >
                {{ formatLabel(alert.severity) }}
              </span>

            </td>

            <td
              class="p-4 text-xs text-sg-muted
                     whitespace-nowrap"
            >
              {{ formatDate(alert.timestamp) }}
            </td>

            <td class="p-4">

              <span
                class="text-xs whitespace-nowrap"
                :class="alert.is_resolved
                  ? 'text-sg-success'
                  : 'text-sg-warning'"
              >
                {{
                  alert.is_resolved
                    ? 'Zatvoreno'
                    : 'Otvoreno'
                }}
              </span>

            </td>

            <td class="p-4">

              <div class="flex items-center gap-2">

                <button
                  class="p-2 rounded-lg
                         bg-sg-background
                         hover:text-sg-primary"
                  title="Detalji upozorenja"
                  aria-label="Detalji upozorenja"
                  @click="selectedAlert = alert"
                >
                  <Eye :size="17" />
                </button>

                <button
                  v-if="!alert.is_resolved"
                  class="p-2 rounded-lg
                         bg-emerald-500/10
                         text-sg-success
                         hover:bg-emerald-500/20"
                  title="Zatvori upozorenje"
                  aria-label="Zatvori upozorenje"
                  :disabled="resolvingId !== null"
                  @click="resolveAlert(alert)"
                >
                  <CheckCircle :size="17" />
                </button>

              </div>

            </td>

          </tr>

          <tr v-if="!alerts.length">

            <td
              colspan="8"
              class="p-10 text-center text-sg-muted"
            >
              Nema upozorenja koja odgovaraju kriterijima.
            </td>

          </tr>

        </tbody>

      </table>

    </div>

    <!-- Detalji upozorenja -->
    <Teleport to="body">

      <div
        v-if="selectedAlert"
        class="fixed inset-0 z-[100]
               bg-black/70 flex items-center
               justify-center p-4"
        @click.self="selectedAlert = null"
        @keydown.esc="selectedAlert = null"
      >

        <div
          role="dialog"
          aria-modal="true"
          aria-label="Detalji upozorenja"
          class="w-full max-w-lg bg-sg-card
                 border border-sg-border
                 rounded-xl p-6 space-y-5
                 max-h-[90vh] overflow-y-auto"
        >

          <div class="flex justify-between items-center">

            <h2 class="text-lg font-semibold">
              Upozorenje #{{ selectedAlert.id }}
            </h2>

            <button
              class="text-sg-muted hover:text-sg-text"
              aria-label="Zatvori detalje"
              @click="selectedAlert = null"
            >
              <X :size="22" />
            </button>

          </div>

          <div
            class="grid grid-cols-2 gap-4 text-sm"
          >

            <div>
              <p class="text-sg-muted text-xs">Uređaj</p>
              <p class="mt-1">{{ selectedAlert.device_name }}</p>
            </div>

            <div>
              <p class="text-sg-muted text-xs">Senzor</p>
              <p class="mt-1">
                {{
                  sensorLabels[selectedAlert.sensor_type]
                  || selectedAlert.sensor_type
                }}
              </p>
            </div>

            <div>
              <p class="text-sg-muted text-xs">Anomalija</p>
              <p class="mt-1">
                {{ formatLabel(selectedAlert.anomaly_type) }}
              </p>
            </div>

            <div>
              <p class="text-sg-muted text-xs">Vrijednost</p>
              <p class="mt-1">
                {{ formatValue(selectedAlert) }}
              </p>
            </div>

            <div>
              <p class="text-sg-muted text-xs">Ozbiljnost</p>
              <p class="mt-1">
                {{ formatLabel(selectedAlert.severity) }}
              </p>
            </div>

            <div>
              <p class="text-sg-muted text-xs">Vrijeme anomalije</p>
              <p class="mt-1">
                {{ formatDate(selectedAlert.timestamp) }}
              </p>
            </div>

            <div>
              <p class="text-sg-muted text-xs">Status</p>
              <p class="mt-1">
                {{
                  selectedAlert.is_resolved
                    ? 'Zatvoreno'
                    : 'Otvoreno'
                }}
              </p>
            </div>

            <div>
              <p class="text-sg-muted text-xs">Vrijeme zatvaranja</p>
              <p class="mt-1">
                {{ formatDate(selectedAlert.resolved_at) }}
              </p>
            </div>

          </div>

          <div class="bg-sg-background rounded-lg p-4">

            <p class="text-xs text-sg-muted mb-2">
              Opis detektirane anomalije
            </p>

            <p class="text-sm leading-relaxed">
              {{ selectedAlert.message }}
            </p>

          </div>

          <button
            class="w-full bg-sg-background
                   border border-sg-border
                   rounded-lg p-3 text-sm
                   hover:text-sg-primary"
            @click="selectedAlert = null"
          >
            Zatvori detalje
          </button>

        </div>

      </div>

    </Teleport>

  </div>
</template>