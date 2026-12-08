import { useEffect, useMemo, useRef, useState } from 'react';
import Icon from './Icon';

const normalize = (value = '') =>
  String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[đĐ]/g, 'd')
    .toLowerCase()
    .trim();

export default function SkillPicker({
  catalog = [],
  selectedIds = [],
  onToggle,
  onCreateSkill = null,
  placeholder = 'Gõ tên kỹ năng để tìm hoặc thêm mới (vd: Node.js, NestJS, Python)...',
  disabled = false,
}) {
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(0);
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState('');
  const containerRef = useRef(null);
  const inputRef = useRef(null);

  const normalizedCatalog = useMemo(
    () =>
      (Array.isArray(catalog) ? catalog : [])
        .map((item) => ({
          id: String(item.id ?? item._id ?? ''),
          name: String(item.name || '').trim(),
          category: item.category || '',
        }))
        .filter((item) => item.id && item.name),
    [catalog]
  );

  const selectedSet = useMemo(() => new Set((selectedIds || []).map(String)), [selectedIds]);

  const selectedSkills = useMemo(() => {
    const byId = new Map(normalizedCatalog.map((item) => [item.id, item]));
    return (selectedIds || [])
      .map(String)
      .map((id) => byId.get(id))
      .filter(Boolean);
  }, [normalizedCatalog, selectedIds]);

  const trimmedQuery = query.trim();
  const normalizedQuery = normalize(trimmedQuery);

  const suggestions = useMemo(() => {
    if (!normalizedQuery) {
      return normalizedCatalog.filter((item) => !selectedSet.has(item.id)).slice(0, 12);
    }

    const scored = [];
    for (const item of normalizedCatalog) {
      const normName = normalize(item.name);
      const normCat = normalize(item.category);
      let rank = -1;
      if (normName === normalizedQuery) rank = 0;
      else if (normName.startsWith(normalizedQuery)) rank = 1;
      else if (normName.includes(normalizedQuery)) rank = 2;
      else if (normCat && normCat.includes(normalizedQuery)) rank = 3;

      if (rank !== -1) {
        scored.push({ item, rank, selected: selectedSet.has(item.id) });
      }
    }

    scored.sort((a, b) => {
      if (a.rank !== b.rank) return a.rank - b.rank;
      if (a.selected !== b.selected) return a.selected ? 1 : -1;
      return a.item.name.localeCompare(b.item.name, 'vi');
    });

    return scored.slice(0, 14).map((entry) => entry.item);
  }, [normalizedCatalog, normalizedQuery, selectedSet]);

  const hasExactMatch = useMemo(
    () =>
      Boolean(normalizedQuery) &&
      normalizedCatalog.some((item) => normalize(item.name) === normalizedQuery),
    [normalizedCatalog, normalizedQuery]
  );

  const canCreate = Boolean(onCreateSkill && trimmedQuery && !hasExactMatch && !disabled);
  const totalOptions = suggestions.length + (canCreate ? 1 : 0);

  useEffect(() => {
    const handleOutsideClick = (event) => {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleOutsideClick);
    return () => document.removeEventListener('mousedown', handleOutsideClick);
  }, []);

  const handleSelectSkill = (skill) => {
    if (disabled) return;
    onToggle?.(skill.id);
    setQuery('');
    setActiveIndex(0);
    setCreateError('');
    inputRef.current?.focus();
  };

  const handleCreate = async () => {
    if (!canCreate || creating) return;
    setCreating(true);
    setCreateError('');
    try {
      await onCreateSkill(trimmedQuery);
      setQuery('');
      setActiveIndex(0);
      setOpen(false);
      inputRef.current?.focus();
    } catch (err) {
      setCreateError(err?.message || 'Không thể thêm kỹ năng mới.');
    } finally {
      setCreating(false);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Escape') {
      setOpen(false);
      return;
    }
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      if (!open) {
        setOpen(true);
        setActiveIndex(0);
        return;
      }
      if (totalOptions > 0) {
        setActiveIndex((prev) => (prev + 1) % totalOptions);
      }
      return;
    }
    if (event.key === 'ArrowUp') {
      event.preventDefault();
      if (open && totalOptions > 0) {
        setActiveIndex((prev) => (prev - 1 + totalOptions) % totalOptions);
      }
      return;
    }
    if (event.key === 'Enter' && open) {
      if (totalOptions === 0) return;
      event.preventDefault();
      if (activeIndex < suggestions.length) {
        handleSelectSkill(suggestions[activeIndex]);
      } else if (canCreate) {
        handleCreate();
      }
    }
  };

  return (
    <div className="skill-picker" ref={containerRef}>
      <div className="skill-picker-selected" aria-label="Kỹ năng đã chọn">
        {selectedSkills.length > 0 ? (
          selectedSkills.map((skill) => (
            <span key={skill.id} className="skill-picker-chip">
              <span>{skill.name}</span>
              <button
                type="button"
                className="skill-picker-chip-remove"
                aria-label={`Bỏ kỹ năng ${skill.name}`}
                disabled={disabled}
                onClick={() => onToggle?.(skill.id)}
              >
                <Icon name="x" size={12} />
              </button>
            </span>
          ))
        ) : (
          <span className="muted small">Chưa chọn kỹ năng nào. Hãy gõ tên kỹ năng bên dưới để tìm và chọn.</span>
        )}
      </div>

      <div className="skill-picker-input-wrap">
        <span className="skill-picker-search-icon">
          <Icon name="search" size={15} />
        </span>
        <input
          ref={inputRef}
          type="text"
          className="input skill-picker-input"
          value={query}
          disabled={disabled || creating}
          placeholder={placeholder}
          autoComplete="off"
          role="combobox"
          aria-expanded={open}
          aria-autocomplete="list"
          onFocus={() => setOpen(true)}
          onChange={(event) => {
            setQuery(event.target.value);
            setActiveIndex(0);
            setCreateError('');
            setOpen(true);
          }}
          onKeyDown={handleKeyDown}
        />
        {query && (
          <button
            type="button"
            className="skill-picker-clear"
            aria-label="Xóa từ khóa tìm kỹ năng"
            onClick={() => {
              setQuery('');
              setActiveIndex(0);
              setCreateError('');
              inputRef.current?.focus();
            }}
          >
            <Icon name="x" size={14} />
          </button>
        )}

        {open && (
          <div className="skill-picker-dropdown" role="listbox">
            {suggestions.length > 0 ? (
              suggestions.map((skill, idx) => {
                const isSelected = selectedSet.has(skill.id);
                const isActive = idx === activeIndex;
                return (
                  <button
                    key={skill.id}
                    type="button"
                    role="option"
                    aria-selected={isSelected}
                    className={`skill-picker-option ${isActive ? 'active' : ''} ${isSelected ? 'selected' : ''}`}
                    onMouseEnter={() => setActiveIndex(idx)}
                    onMouseDown={(event) => event.preventDefault()}
                    onClick={() => handleSelectSkill(skill)}
                  >
                    <span className="skill-picker-option-name">
                      {isSelected ? '✓ ' : '+ '}
                      {skill.name}
                    </span>
                    {skill.category && (
                      <span className="skill-picker-option-cat">{skill.category}</span>
                    )}
                  </button>
                );
              })
            ) : (
              !canCreate && (
                <div className="skill-picker-empty">
                  Không tìm thấy kỹ năng phù hợp với “{trimmedQuery}”.
                </div>
              )
            )}

            {canCreate && (
              <button
                type="button"
                role="option"
                aria-selected={false}
                className={`skill-picker-option skill-picker-create ${activeIndex === suggestions.length ? 'active' : ''}`}
                disabled={creating}
                onMouseEnter={() => setActiveIndex(suggestions.length)}
                onMouseDown={(event) => event.preventDefault()}
                onClick={handleCreate}
              >
                <span className="skill-picker-option-name">
                  <Icon name="plus" size={14} />
                  {creating ? `Đang thêm “${trimmedQuery}”…` : `Thêm kỹ năng mới “${trimmedQuery}”`}
                </span>
                <span className="skill-picker-option-cat">Tạo mới</span>
              </button>
            )}
          </div>
        )}
      </div>

      {createError && (
        <p className="small" style={{ color: '#dc2626', margin: '6px 0 0' }} role="alert">
          {createError}
        </p>
      )}
    </div>
  );
}
