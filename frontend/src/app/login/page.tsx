"use client";

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { insforge } from '@/lib/insforge';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [otp, setOtp] = useState('');
  const [isLogin, setIsLogin] = useState(true);
  const [isVerifying, setIsVerifying] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      if (isVerifying) {
        const { data, error } = await insforge.auth.verifyEmail({
          email,
          otp,
        });
        if (error) throw error;
        if (data?.accessToken) {
          router.push('/');
        }
      } else if (isLogin) {
        const { error } = await insforge.auth.signInWithPassword({
          email,
          password,
        });
        if (error) throw error;
        router.push('/');
      } else {
        const { data, error } = await insforge.auth.signUp({
          email,
          password,
        });
        if (error) throw error;
        
        if (data?.requireEmailVerification) {
          setIsVerifying(true);
          setError('Account created. Please check your email for the 6-digit verification code.');
        } else {
          setIsLogin(true);
          setError('Account created. You can now sign in.');
        }
      }
    } catch (err: any) {
      setError(err.message || 'An error occurred during authentication.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-zinc-950 text-zinc-100">
      <div className="max-w-md w-full p-8 bg-zinc-900 border border-zinc-800 rounded-xl shadow-2xl">
        <h2 className="text-2xl font-bold mb-6 text-center text-zinc-50">
          {isVerifying ? 'Verify Email' : isLogin ? 'Sign In' : 'Create Account'}
        </h2>
        
        {error && (
          <div className={`mb-4 p-3 rounded text-sm border ${error.includes('created') ? 'bg-green-900/50 border-green-500/50 text-green-200' : 'bg-red-900/50 border-red-500/50 text-red-200'}`}>
            {error}
          </div>
        )}

        <form onSubmit={handleAuth} className="space-y-4">
          {!isVerifying && (
            <>
              <div>
                <label className="block text-sm font-medium text-zinc-400 mb-1">Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-4 py-2 bg-zinc-800 border border-zinc-700 rounded-lg focus:ring-2 focus:ring-blue-500 focus:outline-none text-zinc-100"
                  required
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-zinc-400 mb-1">Password</label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-4 py-2 bg-zinc-800 border border-zinc-700 rounded-lg focus:ring-2 focus:ring-blue-500 focus:outline-none text-zinc-100"
                  required
                />
              </div>
            </>
          )}

          {isVerifying && (
            <div>
              <label className="block text-sm font-medium text-zinc-400 mb-1">6-Digit Verification Code</label>
              <input
                type="text"
                value={otp}
                onChange={(e) => setOtp(e.target.value)}
                className="w-full px-4 py-2 bg-zinc-800 border border-zinc-700 rounded-lg focus:ring-2 focus:ring-blue-500 focus:outline-none text-zinc-100"
                required
                maxLength={6}
                placeholder="123456"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2 px-4 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition-colors disabled:opacity-50"
          >
            {loading ? 'Processing...' : isVerifying ? 'Verify' : isLogin ? 'Sign In' : 'Sign Up'}
          </button>
        </form>

        {!isVerifying && (
          <p className="mt-6 text-center text-sm text-zinc-400">
            {isLogin ? "Don't have an account? " : "Already have an account? "}
            <button
              onClick={() => {
                setIsLogin(!isLogin);
                setError('');
              }}
              className="text-blue-400 hover:text-blue-300 font-medium"
            >
              {isLogin ? 'Sign up' : 'Sign in'}
            </button>
          </p>
        )}
        
        {isVerifying && (
          <p className="mt-6 text-center text-sm text-zinc-400">
            <button
              onClick={() => {
                setIsVerifying(false);
                setIsLogin(true);
                setError('');
              }}
              className="text-blue-400 hover:text-blue-300 font-medium"
            >
              Back to sign in
            </button>
          </p>
        )}
      </div>
    </div>
  );
}
