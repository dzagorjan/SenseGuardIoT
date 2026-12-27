<script setup>
import { Settings } from 'lucide-vue-next'
import PagePlaceholder from '@/components/PagePlaceholder.vue'
</script>

<template>
  <PagePlaceholder
    title="Postavke sustava"
    description="Konfiguracija graničnih vrijednosti i pravila detekcije anomalija."
    :icon="Settings"
  />
</template>