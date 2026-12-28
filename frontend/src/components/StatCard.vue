<script setup>
defineProps({

  title: {
    type: String,
    required: true
  },

  value: {
    type: [Number, String],
    required: true
  },

  icon: {
    type: [Object, Function],
    required: true
  },

  color: {
    type: String,
    default: 'text-sg-primary'
  },

  description: {
    type: String,
    default: ''
  }

})
</script>

<template>
  <div
    class="bg-sg-card border border-sg-border
           rounded-xl p-5 hover:border-slate-500
           transition-colors"
  >

    <div class="flex items-center justify-between">

      <p class="text-sm text-sg-muted">
        {{ title }}
      </p>

      <div
        class="bg-sg-background rounded-lg p-2.5"
        :class="color"
      >
        <component :is="icon" :size="22" />
      </div>

    </div>

    <p
      class="text-3xl font-bold mt-3 tabular-nums"
      :class="color"
    >
      {{ value }}
    </p>

    <p class="text-xs text-sg-muted mt-2">
      {{ description }}
    </p>

  </div>
</template>