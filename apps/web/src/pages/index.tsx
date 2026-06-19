import Head from 'next/head';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { useEffect } from 'react';

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    // Check if user is authenticated
    const token = localStorage.getItem('auth_token');
    if (token) {
      router.push('/dashboard');
    }
  }, [router]);

  return (
    <>
      <Head>
        <title>Atlas Worlds - Enterprise AI World Models Platform</title>
        <meta
          name="description"
          content="Build, train, deploy, and simulate AI world models"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <main className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800">
        <nav className="flex items-center justify-between px-6 py-4 border-b border-slate-700">
          <div className="text-2xl font-bold text-white">🌍 Atlas Worlds</div>
          <div className="flex gap-4">
            <Link
              href="/auth/login"
              className="px-6 py-2 rounded-lg border border-slate-600 text-white hover:bg-slate-700 transition"
            >
              Login
            </Link>
            <Link
              href="/auth/register"
              className="px-6 py-2 rounded-lg bg-blue-600 text-white hover:bg-blue-700 transition"
            >
              Sign Up
            </Link>
          </div>
        </nav>

        <div className="max-w-6xl mx-auto px-6 py-20">
          <div className="text-center mb-12">
            <h1 className="text-5xl font-bold text-white mb-4">
              Enterprise-Grade World Models Platform
            </h1>
            <p className="text-xl text-slate-300 mb-8">
              Build, train, deploy, and simulate AI world models at scale.
              Combine the power of Dreamer, Genie, and NVIDIA Omniverse.
            </p>
            <div className="flex gap-4 justify-center">
              <Link
                href="/auth/register"
                className="px-8 py-3 rounded-lg bg-blue-600 text-white font-semibold hover:bg-blue-700 transition"
              >
                Get Started
              </Link>
              <Link
                href="#features"
                className="px-8 py-3 rounded-lg border border-blue-600 text-blue-400 font-semibold hover:bg-blue-600/10 transition"
              >
                Learn More
              </Link>
            </div>
          </div>

          <div id="features" className="grid grid-cols-1 md:grid-cols-3 gap-8 my-20">
            {[
              {
                title: '🧠 World Models',
                description: 'Train Dreamer, Genie, V-JEPA and custom architectures',
              },
              {
                title: '⚙️ Physics Simulation',
                description: 'Deterministic simulation with multi-agent support',
              },
              {
                title: '🎨 Visual Editor',
                description: 'Collaborative, real-time world editing experience',
              },
              {
                title: '📊 Training Dashboard',
                description: 'Monitor metrics, losses, and training progress',
              },
              {
                title: '🤖 AI Assistant',
                description: 'Natural language interface for world generation',
              },
              {
                title: '🚀 Production Ready',
                description: 'Enterprise-grade infrastructure and deployment',
              },
            ].map((feature) => (
              <div
                key={feature.title}
                className="p-6 rounded-lg bg-slate-800 border border-slate-700 hover:border-slate-600 transition"
              >
                <h3 className="text-lg font-semibold text-white mb-2">
                  {feature.title}
                </h3>
                <p className="text-slate-400">{feature.description}</p>
              </div>
            ))}
          </div>

          <div className="mt-20 p-8 rounded-lg bg-slate-800 border border-slate-700">
            <h2 className="text-2xl font-bold text-white mb-4">
              Ready to start building worlds?
            </h2>
            <p className="text-slate-300 mb-6">
              Create your account and join thousands of researchers and developers building the future of AI simulation.
            </p>
            <Link
              href="/auth/register"
              className="inline-block px-8 py-3 rounded-lg bg-blue-600 text-white font-semibold hover:bg-blue-700 transition"
            >
              Sign Up Now
            </Link>
          </div>
        </div>
      </main>
    </>
  );
}
