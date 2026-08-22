import { useState, useRef, useEffect } from 'react'
import './AutocompleteInput.css'

/**
 * Reusable autocomplete input.
 * Props:
 *   value, onChange(val)  — controlled input
 *   suggestions           — array of { label, sublabel, value }
 *   placeholder
 *   icon                  — React node
 *   onInputChange(text)   — called on every keystroke (for async fetch)
 */
export default function AutocompleteInput({
  value, onChange, suggestions = [], placeholder, icon, onInputChange,
}) {
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState(value || '')
  const ref = useRef(null)

  // sync external value changes (e.g. on clear)
  useEffect(() => { setQuery(value || '') }, [value])

  // close on outside click
  useEffect(() => {
    const handler = (e) => { if (ref.current && !ref.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const handleInput = (e) => {
    const v = e.target.value
    setQuery(v)
    onChange(v)
    onInputChange?.(v)
    setOpen(true)
  }

  const handleSelect = (item) => {
    setQuery(item.label)
    onChange(item.value)
    setOpen(false)
  }

  const filtered = suggestions.filter(s =>
    s.label?.toLowerCase().includes(query.toLowerCase()) ||
    s.sublabel?.toLowerCase().includes(query.toLowerCase()) ||
    s.value?.toLowerCase().includes(query.toLowerCase())
  ).slice(0, 8)

  return (
    <div className="autocomplete-wrap" ref={ref}>
      <div className="input-icon-wrap">
        {icon && <span className="input-icon">{icon}</span>}
        <input
          className="form-input"
          placeholder={placeholder}
          value={query}
          onChange={handleInput}
          onFocus={() => query.length >= 0 && setOpen(true)}
          style={{ paddingLeft: icon ? '2.5rem' : '0.875rem' }}
          autoComplete="off"
        />
      </div>

      {open && filtered.length > 0 && (
        <ul className="autocomplete-dropdown">
          {filtered.map((item, i) => (
            <li key={i} className="autocomplete-item" onMouseDown={() => handleSelect(item)}>
              <span className="autocomplete-label">{item.label}</span>
              {item.sublabel && <span className="autocomplete-sub">{item.sublabel}</span>}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
