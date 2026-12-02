// This source code is freely given for the sake of the gospel (Matthew 10:8)
// and is licensed under MIT No Attribution (MIT-0).

import { nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'

// Arriving with #<id> on a page whose content loads after it opens, bring that part into view
// once *resource* has loaded. The router leaves these pages' scrolling to this (see router.js).
export function scrollToHashWhenLoaded(resource) {
  const route = useRoute()
  watch(
    () => [resource.data, route.hash],
    async () => {
      if (!resource.data || !route.hash) return
      await nextTick()
      document.getElementById(decodeURIComponent(route.hash.slice(1)))?.scrollIntoView({ block: 'start' })
    },
    { immediate: true },
  )
}
