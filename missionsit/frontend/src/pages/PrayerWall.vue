<!-- This source code is freely given for the sake of the gospel (Matthew 10:8)
     and is licensed under MIT No Attribution (MIT-0). -->
<script setup>
import { computed, ref } from 'vue'
import PageState from '@/components/PageState.vue'
import PrayerCard from '@/components/PrayerCard.vue'
import PrayerForm from '@/components/PrayerForm.vue'
import { pageResource, site } from '@/data'
import { scrollToHashWhenLoaded } from '@/scrollToHash'
import { plural } from '@/utils'

const wall = pageResource('get_prayer_wall')
scrollToHashWhenLoaded(wall)
const view = ref('praying')
const category = ref('')

const requests = computed(() => wall.data?.requests || [])
const praying = computed(() => requests.value.filter((r) => !r.answered))
const answered = computed(() => requests.value.filter((r) => r.answered))
const inView = computed(() => (view.value === 'answered' ? answered.value : praying.value))
// Only the categories that have a request in this view, in the order the desk lists them.
const categories = computed(() => {
  const present = new Set(inView.value.map((r) => r.category).filter(Boolean))
  return (wall.data?.categories || []).filter((c) => present.has(c))
})
const shown = computed(() => inView.value.filter((r) => !category.value || r.category === category.value))

function choose(next) {
  view.value = next
  category.value = ''
}
</script>

<template>
  <div class="page pt-12">
    <div class="flex flex-wrap items-end justify-between gap-6">
      <div class="max-w-2xl">
        <h1 class="heading t-h1">Prayer Wall</h1>
        <p class="t-lead mt-3 text-ink-soft">
          What our missionaries and the people around us are asking God for. Pray for one, tap the button to say you did, and come back to see what He has answered.
        </p>
        <p class="mt-3 text-sm italic text-ink-soft">
          "The effectual fervent prayer of a righteous man availeth much." James 5:16
        </p>
      </div>
      <a
        v-if="site.data?.enable_prayer_requests"
        href="#ask"
        class="rounded-full bg-airmail px-5 py-3 text-sm font-semibold text-white hover:bg-airmail-dark lg:hidden"
      >
        Ask for prayer
      </a>
    </div>

    <div class="mt-10 grid gap-10 lg:grid-cols-[minmax(0,1fr)_21rem]">
      <PageState :resource="wall" v-slot="{ data }">
        <section aria-label="Prayer requests">
          <div class="flex flex-wrap items-center gap-3">
            <div class="inline-flex rounded-full border border-ink/10 p-1" role="group" aria-label="Which requests">
              <button
                v-for="t in [['praying', 'Praying now', praying.length], ['answered', 'Answered', answered.length]]"
                :key="t[0]"
                type="button"
                :aria-pressed="view === t[0]"
                class="rounded-full px-4 py-1.5 text-sm font-medium"
                :class="view === t[0] ? (t[0] === 'answered' ? 'bg-sage text-white' : 'bg-airmail text-white') : 'text-ink-soft hover:text-ink'"
                @click="choose(t[0])"
              >
                {{ t[1] }} <span class="tabular-nums opacity-80">{{ t[2] }}</span>
              </button>
            </div>
          </div>

          <div v-if="categories.length > 1" class="mt-4 flex flex-wrap gap-2" role="group" aria-label="Filter by what it is about">
            <button v-for="c in ['', ...categories]" :key="c || 'all'" type="button" class="chip" :aria-pressed="category === c" @click="category = c">
              {{ c || 'Everything' }}
            </button>
          </div>

          <div v-if="shown.length" class="mt-6 grid gap-5 sm:grid-cols-2">
            <PrayerCard v-for="r in shown" :key="r.name" :request="r" />
          </div>
          <div v-else class="mt-6 rounded-6 border border-dashed border-ink/15 px-6 py-12 text-center">
            <span class="lucide-hand-heart mx-auto block size-8 text-ink-soft/60" aria-hidden="true" />
            <p class="mt-3 font-medium text-ink">
              {{ view === 'answered' ? 'No answered prayer on the wall yet.' : 'No requests on the wall right now.' }}
            </p>
            <p class="mt-1 text-sm text-ink-soft">
              <template v-if="view === 'answered'">When a request is answered, it moves here so we can give thanks together.</template>
              <template v-else-if="site.data?.enable_prayer_requests">Be the first to ask. <a href="#ask" class="font-semibold text-airmail hover:underline">Ask for prayer</a></template>
              <template v-else>Requests appear here once our missionaries share them.</template>
            </p>
          </div>
          <p v-if="data.requests.length" class="mt-6 text-sm text-ink-soft">
            {{ plural(praying.length, 'request', 'requests') }} being prayed for, {{ answered.length }} answered this year.
          </p>
        </section>
      </PageState>

      <aside class="lg:sticky lg:top-24 lg:self-start">
        <PrayerForm v-if="site.data?.enable_prayer_requests" :categories="wall.data?.categories || []" />
        <div v-else-if="site.data" class="rounded-7 bg-mist p-5 text-sm text-ink-soft">
          The Prayer Wall is not taking new requests right now. You can still pray for the ones here.
        </div>
      </aside>
    </div>
  </div>
</template>
