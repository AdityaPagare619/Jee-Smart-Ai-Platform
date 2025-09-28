import React from 'react';
import { useQuery } from '@tanstack/react-query';
import api from '../services/apiClient';
import LoadingSpinner from '../components/LoadingSpinner';

interface Stat { label: string; value: number; }

export default function Analytics() {
  const { data, isLoading, error } = useQuery<Stat[]>(
    ['analytics'],
    () => api.get('/analytics').then(res => res.data)
  );

  if (isLoading) return <LoadingSpinner />;
  if (error) return <p className="text-red-500">Failed to load analytics.</p>;

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6">Performance Analytics</h1>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {data!.map(stat => (
          <div key={stat.label} className="p-4 bg-white rounded shadow">
            <h2 className="text-xl">{stat.label}</h2>
            <p className="text-3xl font-semibold">{stat.value}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
