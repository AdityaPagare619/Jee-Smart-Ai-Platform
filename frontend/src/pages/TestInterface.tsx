import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { fetchQuestion, submitAnswer } from '../services/api';
import QuestionCard from '../components/QuestionCard';
import LoadingSpinner from '../components/LoadingSpinner';
import './TestInterface.css';

interface Question {
  question_id: string;
  stem_text: string;
  options: string[];
  difficulty_calibrated: number;
}

const TestInterface: React.FC = () => {
  const { examId } = useParams<{ examId: string }>();
  const navigate = useNavigate();

  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [selectedOption, setSelectedOption] = useState<string | null>(null);

  useEffect(() => {
    const loadQuestions = async () => {
      try {
        const qlist = await fetchQuestion(examId!);
        setQuestions(qlist);
      } catch (err) {
        console.error('Failed to load questions', err);
      } finally {
        setLoading(false);
      }
    };
    loadQuestions();
  }, [examId]);

  const handleOptionSelect = (option: string) => {
    setSelectedOption(option);
  };

  const handleSubmit = async () => {
    if (selectedOption == null) return;
    setSubmitting(true);
    try {
      await submitAnswer({
        exam_id: examId!,
        question_id: questions[currentIndex].question_id,
        selected: selectedOption,
      });
      if (currentIndex + 1 < questions.length) {
        setCurrentIndex(currentIndex + 1);
        setSelectedOption(null);
      } else {
        navigate(`/results/${examId}`);
      }
    } catch (err) {
      console.error('Submit failed', err);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  const q = questions[currentIndex];
  return (
    <div className="test-interface">
      <header>
        <h1>Test Interface</h1>
        <p>
          Question {currentIndex + 1} of {questions.length}
        </p>
      </header>
      <main>
        <QuestionCard
          questionId={q.question_id}
          stemText={q.stem_text}
          options={q.options}
          selectedOption={selectedOption}
          onSelect={handleOptionSelect}
        />
      </main>
      <footer>
        <button
          className="submit-btn"
          onClick={handleSubmit}
          disabled={submitting || selectedOption == null}
        >
          {submitting ? 'Submitting…' : 'Submit'}
        </button>
      </footer>
    </div>
  );
};

export default TestInterface;
