import Head from 'next/head';
import { useRouter } from 'next/router';
import { useState } from 'react';
import { Viewport } from '@/components/Editor/Viewport';
import { Hierarchy } from '@/components/Editor/Hierarchy';
import { Inspector } from '@/components/Editor/Inspector';

interface SceneObject {
  id: string;
  name: string;
  type: string;
  children?: SceneObject[];
  isVisible: boolean;
  isLocked: boolean;
  position: { x: number; y: number; z: number };
  rotation: { x: number; y: number; z: number };
  scale: { x: number; y: number; z: number };
  properties: Record<string, any>;
}

export default function EditorPage() {
  const router = useRouter();
  const { worldId } = router.query;
  const [selectedObjectId, setSelectedObjectId] = useState<string | null>(null);
  const [sceneObjects, setSceneObjects] = useState<SceneObject[]>([
    {
      id: '1',
      name: 'Cube',
      type: 'mesh',
      isVisible: true,
      isLocked: false,
      position: { x: 0, y: 0, z: 0 },
      rotation: { x: 0, y: 0, z: 0 },
      scale: { x: 1, y: 1, z: 1 },
      properties: { material: 'standard', color: '#3b82f6' },
    },
  ]);

  const selectedObject = sceneObjects.find((o) => o.id === selectedObjectId);

  const handleRename = (id: string, name: string) => {
    setSceneObjects(
      sceneObjects.map((o) => (o.id === id ? { ...o, name } : o))
    );
  };

  const handleDelete = (id: string) => {
    setSceneObjects(sceneObjects.filter((o) => o.id !== id));
    if (selectedObjectId === id) {
      setSelectedObjectId(null);
    }
  };

  const handlePropertyChange = (property: string, value: any) => {
    if (!selectedObject) return;
    setSceneObjects(
      sceneObjects.map((o) =>
        o.id === selectedObject.id ? { ...o, [property]: value } : o
      )
    );
  };

  return (
    <>
      <Head>
        <title>World Editor - Atlas Worlds</title>
      </Head>

      <main className="flex h-screen bg-slate-900">
        {/* Sidebar - Hierarchy */}
        <Hierarchy
          objects={sceneObjects}
          selectedId={selectedObjectId || undefined}
          onSelect={setSelectedObjectId}
          onRename={handleRename}
          onDelete={handleDelete}
        />

        {/* Main - Viewport */}
        <div className="flex-1 flex flex-col">
          <header className="h-12 bg-slate-800 border-b border-slate-700 px-4 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-semibold text-white">World Editor</h1>
              {worldId && (
                <span className="text-xs text-slate-400 ml-4">
                  World: {worldId}
                </span>
              )}
            </div>
            <div className="flex items-center gap-2">
              <button className="px-4 py-2 rounded-lg bg-blue-600 text-white text-sm hover:bg-blue-700">
                Save
              </button>
              <button className="px-4 py-2 rounded-lg border border-slate-600 text-slate-300 text-sm hover:bg-slate-700">
                Publish
              </button>
            </div>
          </header>

          <div className="flex-1 overflow-hidden">
            <Viewport sceneData={sceneObjects} />
          </div>
        </div>

        {/* Sidebar - Inspector */}
        <Inspector
          object={
            selectedObject
              ? {
                  ...selectedObject,
                  id: selectedObject.id,
                  name: selectedObject.name,
                  type: selectedObject.type,
                }
              : undefined
          }
          onPropertyChange={handlePropertyChange}
        />
      </main>
    </>
  );
}
