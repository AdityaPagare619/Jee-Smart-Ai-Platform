import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuestion, usePostBKT } from '../hooks/useQuestions';
import LoadingSpinner from '../components/LoadingSpinner';
import LazyImage from '../components/LazyImage';
import QuestionCard from '../components/QuestionCard';

export default function QuestionViewer() {
  const { examId, idx } = useParams<{ examId: string; idx: string }>();
  const questionIdx = parseInt(idx!, 10);
  const navigate = useNavigate();
  const { data, isLoading } = useQuestion(examId!, questionIdx);
  const mutation = usePostBKT();
  const [selected, setSelected] = useState<number | null>(null);

  if (isLoading) return <LoadingSpinner />;

  const question = data!;
  const total = question.totalQuestions;

  const handleNext = () => {
    if (selected !== null) {
      mutation.mutate({ examId, questionIdx, answer: selected });
    }
    const next = questionIdx + 1;
    if (next < total) {
      navigate(`/exam/${examId}/question/${next}`);
    } else {
      navigate('/analytics');
    }
  };

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">{question.title}</h1>
      {question.imageSrc && (
        <LazyImage src={question.imageSrc} alt="Question diagram" className="mb-4" />
      )}
      <QuestionCard
        options={question.options}
        selected={selected}
        onSelect={setSelected}
      />
      <button
        className="mt-4 bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
        onClick={handleNext}
        disabled={mutation.isLoading}
      >
        {mutation.isLoading ? <LoadingSpinner /> : 'Next'}
      </button>
    </div>
  );
}
