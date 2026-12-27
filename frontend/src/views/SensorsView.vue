<script setup>
import { Activity } from 'lucide-vue-next'
import PagePlaceholder from '@/components/PagePlaceholder.vue'
</script>

<template>
  <PagePlaceholder
    title="Senzorski podaci"
    description="Pregled temperature, vibracija, električne snage i povijesnih očitanja."
    :icon="Activity"
  />
</template>