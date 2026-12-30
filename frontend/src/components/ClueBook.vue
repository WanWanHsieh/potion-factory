<script setup lang="ts">
// 線索筆記。追溯和拆紙條時會自動更新，調查桌和召回令都看得到。
import { clues } from '../clues'
</script>

<template>
  <section class="panel clue-book">
    <h2 class="small">線索筆記</h2>
    <p v-if="!clues.length" class="muted">還沒有線索。追溯材料後，結果會自動記在這裡。</p>
    <div v-else class="clue-grid">
      <div v-for="c in clues" :key="c.lotNo" class="card clue">
        <h3>{{ c.lotNo }}<small>{{ c.name }}用在：</small></h3>
        <ul>
          <li v-for="p in c.potions" :key="p.lotNo">
            <strong>{{ p.lotNo }}</strong><span v-if="p.text" class="chip" :class="p.kind">{{ p.text }}</span>
          </li>
          <li v-for="wo in c.brewing" :key="wo"><strong>{{ wo }}</strong><span class="chip">熬製中</span></li>
        </ul>
      </div>
    </div>
  </section>
</template>
