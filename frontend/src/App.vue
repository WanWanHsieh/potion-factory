<script setup lang="ts">
import { computed, type Component } from 'vue'
import TopBar from './components/TopBar.vue'
import { game, type Screen } from './game'
import EndingScreen from './screens/EndingScreen.vue'
import HomeScreen from './screens/HomeScreen.vue'
import InvestigateScreen from './screens/InvestigateScreen.vue'
import MixupScreen from './screens/MixupScreen.vue'
import OfficeScreen from './screens/OfficeScreen.vue'
import PlanningScreen from './screens/PlanningScreen.vue'
import RecallScreen from './screens/RecallScreen.vue'

// 用 Screen 當鍵，少放一個畫面就會被 TypeScript 指出來
const screens: Record<Screen, Component> = {
  home: HomeScreen,
  office: OfficeScreen,
  investigate: InvestigateScreen,
  recall: RecallScreen,
  ending: EndingScreen,
  mixup: MixupScreen,
  planning: PlanningScreen,
}
// game.screen 一改變，這裡就會換成對應的畫面元件
const current = computed(() => screens[game.screen])
</script>

<template>
  <TopBar />
  <component :is="current" />
</template>
