// src/features/conversations/customScenario.test.js
import { describe, expect, it } from 'vitest'
import {
  CUSTOM_ROLE_MAX,
  CUSTOM_SITUATION_MAX,
  isUsableSituation,
  toCustomSource,
} from './customScenario'

const fields = (over = {}) => ({
  situation: 'Shopping for clothes',
  partnerRole: '',
  userRole: '',
  formality: 'du',
  ...over,
})

describe('isUsableSituation', () => {
  it('accepts plain text', () => {
    expect(isUsableSituation('Shopping for clothes')).toBe(true)
  })

  it('rejects empty and whitespace-only text', () => {
    expect(isUsableSituation('')).toBe(false)
    expect(isUsableSituation('   \n  ')).toBe(false)
  })

  it('rejects text that is only angle brackets, because the server strips them', () => {
    expect(isUsableSituation('<>')).toBe(false)
    expect(isUsableSituation('<<>>')).toBe(false)
    expect(isUsableSituation(' < > ')).toBe(false)
  })

  it('accepts text that still has content after the brackets are removed', () => {
    expect(isUsableSituation('Buy <b> a jacket')).toBe(true)
  })

  it('rejects null and undefined', () => {
    expect(isUsableSituation(null)).toBe(false)
    expect(isUsableSituation(undefined)).toBe(false)
  })
})

describe('toCustomSource', () => {
  it('builds the exact keys the server reads, under custom', () => {
    expect(toCustomSource(fields({ partnerRole: 'a clerk', userRole: 'a buyer' }))).toEqual({
      custom: {
        situation: 'Shopping for clothes',
        formality: 'du',
        partner_role: 'a clerk',
        user_role: 'a buyer',
      },
    })
  })

  it('turns blank roles into null so the server uses its fallback', () => {
    const { custom } = toCustomSource(fields({ partnerRole: '   ', userRole: '' }))
    expect(custom.partner_role).toBeNull()
    expect(custom.user_role).toBeNull()
  })

  it('trims the situation and the roles', () => {
    const { custom } = toCustomSource(
      fields({ situation: '  Shopping  ', partnerRole: ' a clerk ', userRole: ' a buyer ' }),
    )
    expect(custom.situation).toBe('Shopping')
    expect(custom.partner_role).toBe('a clerk')
    expect(custom.user_role).toBe('a buyer')
  })

  it('passes formality through unchanged', () => {
    expect(toCustomSource(fields({ formality: 'Sie' })).custom.formality).toBe('Sie')
  })
})

describe('caps', () => {
  it('match the backend defaults in Settings', () => {
    expect(CUSTOM_SITUATION_MAX).toBe(300)
    expect(CUSTOM_ROLE_MAX).toBe(100)
  })
})
