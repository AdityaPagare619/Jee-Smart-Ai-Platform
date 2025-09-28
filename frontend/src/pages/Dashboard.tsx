import React from 'react';
import { useExamList } from '../hooks/useQuestions';
import { useNavigate } from 'react-router-dom';
import LoadingSpinner from '../components/LoadingSpinner';

export default function Dashboard() {
  const { data: exams, isLoading, error } = useExamList();
  const navigate = useNavigate();

  if (isLoading) return <LoadingSpinner />;
  if (error) return <p className="text-red-500">Failed to load exams.</p>;

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6">Available Exams</h1>
      <ul className="space-y-4">
        {exams.map((exam: any) => (
          <li
            key={exam.id}
            className="p-4 bg-white rounded shadow hover:bg-gray-50 cursor-pointer"
            onClick={() => navigate(`/exam/${exam.id}/question/0`)}
          >
            <h2 className="text-xl">{exam.name}</h2>
            <p className="text-gray-600">{exam.description}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
