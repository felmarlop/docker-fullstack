<template>
  <v-avatar v-if="isAdmin" :size="badgeSize" class="subscription-badge admin elevation-2">
    <v-icon icon="mdi-shield-account-outline" :size="badgeIconSize" color="primary" />
  </v-avatar>
  <v-avatar
    v-else-if="subscriptionBadge"
    :size="badgeSize"
    :color="subscriptionBadge?.color"
    class="subscription-badge elevation-2"
  >
    <v-icon :icon="subscriptionBadge?.icon" :size="badgeIconSize" color="white" />
  </v-avatar>
</template>

<script setup>
import { computed } from 'vue'
import { PLAN_PROPS } from '@/config/stripe'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const props = defineProps({
  badgeSize: {
    type: Number,
    default: 35,
  },
  badgeIconSize: {
    type: Number,
    default: 22,
  },
  showAdmin: {
    type: Boolean,
    default: true,
  },
})

const subscriptionBadge = computed(() => {
  if (auth.user?.subscription) {
    return PLAN_PROPS[auth.user.subscription.plan]
  }
  return null
})
const isAdmin = computed(() => {
  return props.showAdmin && auth.user?.is_staff
})
</script>
