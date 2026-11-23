// src/features/conversations/customScenario.js
// Pure helpers for the "describe your own conversation" form. No React, no fetch.

// Keep in sync with Settings.custom_situation_max_chars and
// Settings.custom_role_max_chars on the backend (the server enforces them too).
export const CUSTOM_SITUATION_MAX = 300
export const CUSTOM_ROLE_MAX = 100

// Mirrors the server: it removes < and >, trims, and rejects an empty result
// with a 422. Checking here keeps Start disabled instead of failing on the
// opening turn.
export function isUsableSituation(text) {
  if (typeof text !== 'string') return false
  return text.replace(/[<>]/g, '').trim().length > 0
}

const blankToNull = (text) => {
  const trimmed = (text ?? '').trim()
  return trimmed === '' ? null : trimmed
}

// The source object sendTurn expects. A null role makes the server use its
// generic fallback.
export function toCustomSource({ situation, partnerRole, userRole, formality }) {
  return {
    custom: {
      situation: (situation ?? '').trim(),
      formality,
      partner_role: blankToNull(partnerRole),
      user_role: blankToNull(userRole),
    },
  }
}
