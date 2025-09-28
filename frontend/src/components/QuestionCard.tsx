import React from 'react';

interface QuestionCardProps {
  question: {
    id: string;
    text: string;
    options: string[];
    image?: string;
  };
  selectedOption: number | null;
  onOptionSelect: (optionIndex: number) => void;
  showResult?: boolean;
  correctAnswer?: number;
}

const QuestionCard: React.FC<QuestionCardProps> = ({
  question,
  selectedOption,
  onOptionSelect,
  showResult = false,
  correctAnswer
}) => {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">
          {question.text}
        </h3>
        {question.image && (
          <img 
            src={question.image} 
            alt="Question illustration" 
            className="max-w-full h-auto mb-4 rounded"
          />
        )}
      </div>
      
      <div className="space-y-3">
        {question.options.map((option, index) => (
          <button
            key={index}
            onClick={() => onOptionSelect(index)}
            disabled={showResult}
            className={`w-full text-left p-3 rounded-lg border transition-colors ${
              selectedOption === index
                ? showResult
                  ? correctAnswer === index
                    ? 'bg-green-100 border-green-500 text-green-800'
                    : 'bg-red-100 border-red-500 text-red-800'
                  : 'bg-blue-100 border-blue-500 text-blue-800'
                : showResult && correctAnswer === index
                ? 'bg-green-50 border-green-300 text-green-700'
                : 'bg-gray-50 border-gray-300 hover:bg-gray-100'
            }`}
          >
            <span className="font-medium mr-3">
              {String.fromCharCode(65 + index)}.
            </span>
            {option}
          </button>
        ))}
      </div>
    </div>
  );
};

export default QuestionCard;
