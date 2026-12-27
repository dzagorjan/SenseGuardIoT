<script setup>
import { Construction } from 'lucide-vue-next'

defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    required: true
  },
  icon: {
    type: [Object, Function],
    required: true
  }
})
</script>

<template>
  <section>

    <div class="mb-6">

      <h1 class="text-2xl font-bold">
        {{ title }}
      </h1>

      <p class="text-sm text-sg-muted mt-2">
        {{ description }}
      </p>

    </div>

    <div
      class="min-h-80 bg-sg-card
             border border-sg-border rounded-xl
             flex flex-col items-center
             justify-center text-center p-8"
    >

      <div
        class="bg-teal-500/10 text-sg-primary
               rounded-2xl p-5 mb-5"
      >

        <component
          :is="icon"
          :size="42"
        />

      </div>

      <h2 class="text-xl font-semibold">
        {{ title }}
      </h2>

      <p class="text-sg-muted mt-2 max-w-md">
        {{ description }}
      </p>

      <div
        class="flex items-center gap-2 mt-6
               px-3 py-2 rounded-lg
               bg-amber-500/10 text-sg-warning
               text-sm"
      >

        <Construction :size="16" />

        Modul u pripremi

      </div>

    </div>

  </section>
</template>