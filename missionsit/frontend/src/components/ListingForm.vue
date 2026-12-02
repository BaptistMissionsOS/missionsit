<!-- This source code is freely given for the sake of the gospel (Matthew 10:8)
     and is licensed under MIT No Attribution (MIT-0). -->
<script setup>
// Post a free resource for missionaries. No sign-in needed: each post waits for review and
// appears on the Marketplace once someone on the team makes it active.
import { reactive, ref } from 'vue'
import { call } from 'frappe-ui'

defineProps({ types: { type: Array, default: () => [] } })

const FIELDS = ['listing_title', 'listing_type', 'description', 'offered_by', 'city', 'state_province', 'country', 'schedule', 'contact_name', 'email', 'phone', 'website']
const blank = () => Object.fromEntries(FIELDS.map((f) => [f, '']))
const listing = reactive(blank())
const you = reactive({ name: '', email: '', website_url: '' })
const sending = ref(false)
const sent = ref(false)
const error = ref('')

async function submit() {
  error.value = ''
  if (!listing.email.trim() && !listing.phone.trim() && !listing.website.trim()) {
    error.value = 'Add an email, a phone number or a website, so missionaries can reach you.'
    return
  }
  sending.value = true
  try {
    await call('missionsit.api.web.submit_listing', {
      listing: { ...listing },
      submitter_name: you.name,
      submitter_email: you.email,
      website_url: you.website_url,
    })
    Object.assign(listing, blank())
    sent.value = true
  } catch (err) {
    error.value = err?.messages?.[0] || err?.message || 'The post could not be sent. Try again.'
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <section id="post" class="scroll-mt-24 rounded-7 border border-ink/10 p-5 sm:p-7" aria-labelledby="post-title">
    <h2 id="post-title" class="heading t-h2">Post a free resource</h2>
    <p class="mt-2 max-w-2xl text-ink-soft">
      Have something to give a missionary family? A room, a car, your professional care, books or supplies. Post it here. Someone on our team reads each post before it appears.
    </p>

    <div v-if="sent" class="mt-6 rounded-6 bg-sage-tint p-5" role="status">
      <p class="font-semibold text-sage">Thank you for giving. Your post is waiting for review.</p>
      <p class="mt-1 text-sm text-ink-soft">It appears on the Marketplace once our team has read it.</p>
      <button type="button" class="mt-3 text-sm font-semibold text-airmail hover:underline" @click="sent = false">Post another</button>
    </div>

    <form v-else class="mt-6 grid gap-6" @submit.prevent="submit">
      <div class="grid gap-4 sm:grid-cols-2">
        <label class="label sm:col-span-2">
          <span>What are you offering?</span>
          <input v-model="listing.listing_title" class="field" maxlength="140" required placeholder="A furnished room for furlough" />
        </label>
        <label class="label">
          <span>What kind of help it is</span>
          <select v-model="listing.listing_type" class="field" required>
            <option value="" disabled>Choose one</option>
            <option v-for="t in types" :key="t" :value="t">{{ t }}</option>
          </select>
        </label>
        <label class="label">
          <span>Offered by <span class="font-normal text-ink-soft">(church, business or family)</span></span>
          <input v-model="listing.offered_by" class="field" maxlength="140" />
        </label>
        <label class="label sm:col-span-2">
          <span>Describe it</span>
          <textarea v-model="listing.description" class="field font-[inherit]" rows="4" maxlength="2000" required placeholder="What it is, who it is for, and anything a missionary should know." />
        </label>
        <label class="label">
          <span>City</span>
          <input v-model="listing.city" class="field" maxlength="140" autocomplete="address-level2" />
        </label>
        <label class="label">
          <span>State or province</span>
          <input v-model="listing.state_province" class="field" maxlength="140" autocomplete="address-level1" />
        </label>
        <label class="label">
          <span>Country</span>
          <input v-model="listing.country" class="field" maxlength="140" autocomplete="country-name" />
        </label>
        <label class="label">
          <span>When it is available <span class="font-normal text-ink-soft">(optional)</span></span>
          <input v-model="listing.schedule" class="field" maxlength="140" placeholder="Weekdays, or May to September" />
        </label>
      </div>

      <fieldset class="grid gap-4 border-t border-ink/10 pt-5 sm:grid-cols-2">
        <legend class="mb-1 text-sm font-semibold">How missionaries can reach you</legend>
        <p class="-mt-1 text-sm text-ink-soft sm:col-span-2">Shown on your post to signed-in missionaries only. Give at least one way to reach you.</p>
        <label class="label">
          <span>Contact name</span>
          <input v-model="listing.contact_name" class="field" maxlength="140" autocomplete="name" />
        </label>
        <label class="label">
          <span>Email</span>
          <input v-model="listing.email" class="field" type="email" maxlength="140" autocomplete="email" />
        </label>
        <label class="label">
          <span>Phone</span>
          <input v-model="listing.phone" class="field" type="tel" maxlength="140" autocomplete="tel" />
        </label>
        <label class="label">
          <span>Website</span>
          <input v-model="listing.website" class="field" maxlength="140" inputmode="url" placeholder="example.org" />
        </label>
      </fieldset>

      <fieldset class="grid gap-4 border-t border-ink/10 pt-5 sm:grid-cols-2">
        <legend class="mb-1 text-sm font-semibold">About you, for our review team <span class="font-normal text-ink-soft">(optional, never shown)</span></legend>
        <label class="label">
          <span>Your name</span>
          <input v-model="you.name" class="field" maxlength="140" autocomplete="name" />
        </label>
        <label class="label">
          <span>Your email</span>
          <input v-model="you.email" class="field" type="email" maxlength="140" autocomplete="email" />
        </label>
        <!-- Hidden from people; a bot that fills it in is ignored. -->
        <label class="absolute -left-[9999px]" aria-hidden="true">
          Website <input v-model="you.website_url" tabindex="-1" autocomplete="off" />
        </label>
      </fieldset>

      <p v-if="error" class="text-sm font-medium text-[#C33A3A]" role="alert">{{ error }}</p>
      <button type="submit" :disabled="sending" class="justify-self-start rounded-full bg-harvest px-5 py-3 text-sm font-semibold text-white hover:bg-harvest-dark disabled:opacity-60">
        {{ sending ? 'Sending…' : 'Send my post for review' }}
      </button>
    </form>
  </section>
</template>
