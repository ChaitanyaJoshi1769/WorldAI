import Head from 'next/head';
import { useRouter } from 'next/router';
import { useEffect, useState } from 'react';
import Link from 'next/link';

export default function Dashboard() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    if (!token) {
      router.push('/auth/login');
      return;
    }

    // In a real app, fetch user data from API
    setUser({
      name: 'John Doe',
      email: 'john@example.com',
      organization: 'My Organization',
    });
    setIsLoading(false);
  }, [router]);

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('refresh_token');
    router.push('/');
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-slate-900">
        <div className="text-white">Loading...</div>
      </div>
    );
  }

  return (
    <>
      <Head>
        <title>Dashboard - Atlas Worlds</title>
      </Head>

      <main className="min-h-screen bg-slate-900">
        {/* Header */}
        <header className="border-b border-slate-700 bg-slate-800">
          <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
            <h1 className="text-2xl font-bold text-white">🌍 Atlas Worlds</h1>
            <div className="flex items-center gap-6">
              <span className="text-slate-300">{user?.name}</span>
              <button
                onClick={handleLogout}
                className="px-4 py-2 rounded-lg border border-slate-600 text-slate-300 hover:bg-slate-700 transition"
              >
                Logout
              </button>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <div className="max-w-7xl mx-auto px-6 py-12">
          <div className="mb-8">
            <h2 className="text-3xl font-bold text-white mb-2">Welcome, {user?.name}!</h2>
            <p className="text-slate-400">
              Ready to build amazing world models? Let's get started.
            </p>
          </div>

          {/* Quick Actions */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
            {[
              { title: '🌐 Create World', description: 'Start a new world model' },
              { title: '📊 View Datasets', description: 'Manage your training data' },
              { title: '🚀 Training Jobs', description: 'Monitor your training' },
              { title: '⚙️ Settings', description: 'Configure your account' },
            ].map((action) => (
              <div
                key={action.title}
                className="p-6 rounded-lg bg-slate-800 border border-slate-700 hover:border-slate-600 hover:bg-slate-750 cursor-pointer transition"
              >
                <h3 className="text-lg font-semibold text-white mb-2">
                  {action.title}
                </h3>
                <p className="text-slate-400 text-sm">{action.description}</p>
              </div>
            ))}
          </div>

          {/* Recent Activity */}
          <div className="bg-slate-800 border border-slate-700 rounded-lg p-6">
            <h3 className="text-xl font-bold text-white mb-4">Recent Activity</h3>
            <div className="text-slate-400">
              <p>No recent activity yet. Create a new world to get started!</p>
            </div>
          </div>
        </div>
      </main>
    </>
  );
}
