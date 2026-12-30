<script setup lang="ts">
import { STATUS } from '../labels'
import type { WorkOrderStatus } from '../types'

defineProps<{ status: WorkOrderStatus }>()
</script>

<template>
  <span class="chip" :style="{ background: STATUS[status].color }">{{ STATUS[status].text }}</span>
</template>
