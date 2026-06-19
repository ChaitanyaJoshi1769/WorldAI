import React from 'react';

interface PropertyValue {
  x?: number;
  y?: number;
  z?: number;
  w?: number;
  [key: string]: any;
}

interface SceneObjectData {
  id: string;
  name: string;
  type: string;
  position: PropertyValue;
  rotation: PropertyValue;
  scale: PropertyValue;
  properties: Record<string, any>;
}

interface InspectorProps {
  object?: SceneObjectData;
  onPropertyChange?: (property: string, value: any) => void;
}

export function Inspector({ object, onPropertyChange }: InspectorProps) {
  if (!object) {
    return (
      <div className="w-64 bg-slate-800 border-l border-slate-700 p-4">
        <h3 className="text-sm font-semibold text-white">Inspector</h3>
        <p className="text-xs text-slate-400 mt-4">Select an object to inspect</p>
      </div>
    );
  }

  const handleVectorChange = (
    property: string,
    axis: string,
    value: string
  ) => {
    const numValue = parseFloat(value);
    const current = object[property as keyof SceneObjectData] || {};
    const updated = {
      ...current,
      [axis]: numValue,
    };
    onPropertyChange?.(property, updated);
  };

  const renderVectorProperty = (
    label: string,
    property: keyof SceneObjectData
  ) => {
    const value = object[property] as PropertyValue | undefined;
    if (!value) return null;

    return (
      <div key={property} className="mb-4">
        <label className="text-xs font-medium text-slate-300 block mb-2">
          {label}
        </label>
        <div className="space-y-1">
          {['x', 'y', 'z'].map((axis) => (
            <div key={axis} className="flex items-center gap-2">
              <label className="w-6 text-xs text-slate-400">{axis}</label>
              <input
                type="number"
                value={value[axis] || 0}
                onChange={(e) =>
                  handleVectorChange(property as string, axis, e.target.value)
                }
                className="flex-1 px-2 py-1 text-sm bg-slate-700 border border-slate-600 rounded text-white"
                step="0.1"
              />
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="w-64 bg-slate-800 border-l border-slate-700 p-4 overflow-y-auto">
      <h3 className="text-sm font-semibold text-white mb-4">Inspector</h3>

      <div className="space-y-4">
        {/* Name */}
        <div>
          <label className="text-xs font-medium text-slate-300 block mb-1">
            Name
          </label>
          <input
            type="text"
            value={object.name}
            onChange={(e) => onPropertyChange?.('name', e.target.value)}
            className="w-full px-2 py-1 text-sm bg-slate-700 border border-slate-600 rounded text-white"
          />
        </div>

        {/* Type */}
        <div>
          <label className="text-xs font-medium text-slate-300 block mb-1">
            Type
          </label>
          <input
            type="text"
            value={object.type}
            disabled
            className="w-full px-2 py-1 text-sm bg-slate-700 border border-slate-600 rounded text-slate-400 cursor-not-allowed"
          />
        </div>

        {/* Transform Properties */}
        {renderVectorProperty('Position', 'position')}
        {renderVectorProperty('Rotation', 'rotation')}
        {renderVectorProperty('Scale', 'scale')}

        {/* Custom Properties */}
        {Object.keys(object.properties || {}).length > 0 && (
          <div>
            <label className="text-xs font-medium text-slate-300 block mb-2">
              Properties
            </label>
            <div className="space-y-2">
              {Object.entries(object.properties).map(([key, value]) => (
                <div key={key} className="flex items-center gap-2">
                  <label className="text-xs text-slate-400 w-20">{key}</label>
                  <input
                    type="text"
                    value={String(value)}
                    onChange={(e) =>
                      onPropertyChange?.(`properties.${key}`, e.target.value)
                    }
                    className="flex-1 px-2 py-1 text-sm bg-slate-700 border border-slate-600 rounded text-white"
                  />
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
