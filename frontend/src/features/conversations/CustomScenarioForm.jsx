// src/features/conversations/CustomScenarioForm.jsx
import { useState } from 'react'
import {
  CUSTOM_ROLE_MAX,
  CUSTOM_SITUATION_MAX,
  isUsableSituation,
  toCustomSource,
} from './customScenario'
import './CustomScenarioForm.css'

// onStart(source): source is { custom: {...} }, ready for sendTurn.
export default function CustomScenarioForm({ onStart, onCancel }) {
  const [situation, setSituation] = useState('')
  const [partnerRole, setPartnerRole] = useState('')
  const [userRole, setUserRole] = useState('')
  const [formality, setFormality] = useState(null) // 'du' | 'Sie', chosen on purpose

  const canStart = isUsableSituation(situation) && formality !== null

  function handleStart() {
    if (!canStart) return
    onStart(toCustomSource({ situation, partnerRole, userRole, formality }))
  }

  return (
    <div className="custom-form">
      <h2 className="custom-form-title">Describe your own conversation</h2>

      <div className="form-field">
        <label htmlFor="custom-situation">Situation</label>
        <textarea
          id="custom-situation"
          rows={4}
          maxLength={CUSTOM_SITUATION_MAX}
          placeholder="e.g. I'm at a clothes shop and I'm looking for a jacket"
          value={situation}
          aria-describedby="custom-situation-count"
          onChange={(e) => setSituation(e.target.value)}
        />
        {situation && (
          <p className="byte-counter" id="custom-situation-count">
            {situation.length} / {CUSTOM_SITUATION_MAX}
          </p>
        )}
      </div>

      <div className="form-field">
        <label htmlFor="custom-partner-role">Their role (optional)</label>
        <input
          id="custom-partner-role"
          type="text"
          maxLength={CUSTOM_ROLE_MAX}
          value={partnerRole}
          aria-describedby="custom-roles-hint"
          onChange={(e) => setPartnerRole(e.target.value)}
        />
      </div>

      <div className="form-field">
        <label htmlFor="custom-user-role">Your role (optional)</label>
        <input
          id="custom-user-role"
          type="text"
          maxLength={CUSTOM_ROLE_MAX}
          value={userRole}
          aria-describedby="custom-roles-hint"
          onChange={(e) => setUserRole(e.target.value)}
        />
        <p className="form-hint" id="custom-roles-hint">
          Leave the roles blank and the partner will fit the situation.
        </p>
      </div>

      <fieldset className="option-group">
        <legend>Formality</legend>
        <label>
          <input
            type="radio"
            name="custom-formality"
            checked={formality === 'du'}
            onChange={() => setFormality('du')}
          />{' '}
          du (informal)
        </label>
        <label>
          <input
            type="radio"
            name="custom-formality"
            checked={formality === 'Sie'}
            onChange={() => setFormality('Sie')}
          />{' '}
          Sie (formal)
        </label>
      </fieldset>

      <div className="form-actions">
        <button type="button" className="btn btn-primary" disabled={!canStart} onClick={handleStart}>
          Start
        </button>
        <button type="button" className="btn btn-secondary" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>
  )
}
