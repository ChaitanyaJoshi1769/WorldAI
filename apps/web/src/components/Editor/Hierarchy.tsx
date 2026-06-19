import React, { useState } from 'react';

interface SceneObject {
  id: string;
  name: string;
  type: string;
  children?: SceneObject[];
  isVisible: boolean;
  isLocked: boolean;
}

interface HierarchyProps {
  objects: SceneObject[];
  selectedId?: string;
  onSelect?: (id: string) => void;
  onRename?: (id: string, name: string) => void;
  onDelete?: (id: string) => void;
}

export function Hierarchy({
  objects = [],
  selectedId,
  onSelect,
  onRename,
  onDelete,
}: HierarchyProps) {
  const [expandedIds, setExpandedIds] = useState<Set<string>>(new Set());
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editName, setEditName] = useState('');

  const toggleExpanded = (id: string) => {
    const newExpanded = new Set(expandedIds);
    if (newExpanded.has(id)) {
      newExpanded.delete(id);
    } else {
      newExpanded.add(id);
    }
    setExpandedIds(newExpanded);
  };

  const startRename = (id: string, currentName: string) => {
    setEditingId(id);
    setEditName(currentName);
  };

  const finishRename = (id: string) => {
    if (editName && onRename) {
      onRename(id, editName);
    }
    setEditingId(null);
  };

  const renderObject = (obj: SceneObject, depth: number) => {
    const hasChildren = obj.children && obj.children.length > 0;
    const isExpanded = expandedIds.has(obj.id);

    return (
      <div key={obj.id}>
        <div
          className={`flex items-center gap-2 px-2 py-1 cursor-pointer hover:bg-slate-700 ${
            selectedId === obj.id ? 'bg-blue-600' : ''
          }`}
          style={{ paddingLeft: `${depth * 16 + 8}px` }}
          onClick={() => onSelect?.(obj.id)}
        >
          {hasChildren && (
            <button
              onClick={(e) => {
                e.stopPropagation();
                toggleExpanded(obj.id);
              }}
              className="text-xs w-4 h-4 flex items-center justify-center"
            >
              {isExpanded ? '▼' : '▶'}
            </button>
          )}
          {!hasChildren && <div className="w-4" />}

          <span className="text-xs text-gray-300">{obj.type}</span>

          {editingId === obj.id ? (
            <input
              autoFocus
              type="text"
              value={editName}
              onChange={(e) => setEditName(e.target.value)}
              onBlur={() => finishRename(obj.id)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') finishRename(obj.id);
                if (e.key === 'Escape') setEditingId(null);
              }}
              className="flex-1 px-1 py-0 text-sm bg-slate-800 border border-blue-500 rounded text-white"
              onClick={(e) => e.stopPropagation()}
            />
          ) : (
            <span
              className="flex-1 text-sm text-white truncate"
              onDoubleClick={() => startRename(obj.id, obj.name)}
            >
              {obj.name}
            </span>
          )}

          <button
            onClick={(e) => {
              e.stopPropagation();
              onDelete?.(obj.id);
            }}
            className="text-xs text-red-400 hover:text-red-300 opacity-0 group-hover:opacity-100"
          >
            ✕
          </button>
        </div>

        {hasChildren && isExpanded && (
          <div>
            {obj.children!.map((child) => renderObject(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="w-64 bg-slate-800 border-r border-slate-700 p-4 overflow-y-auto">
      <h3 className="text-sm font-semibold text-white mb-4">Hierarchy</h3>
      <div className="space-y-1">
        {objects.length === 0 ? (
          <div className="text-xs text-slate-400">No objects in scene</div>
        ) : (
          objects.map((obj) => renderObject(obj, 0))
        )}
      </div>
    </div>
  );
}
