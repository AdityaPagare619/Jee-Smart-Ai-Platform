import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import QuestionCard from './QuestionCard';

const mockQuestion = {
  id: 'test-1',
  text: 'What is 2 + 2?',
  options: ['3', '4', '5', '6'],
  correctAnswer: 1,
};

describe('QuestionCard', () => {
  test('renders question and options correctly', () => {
    const onOptionSelect = jest.fn();
    
    render(
      <QuestionCard
        question={mockQuestion}
        selectedOption={null}
        onOptionSelect={onOptionSelect}
      />
    );

    expect(screen.getByText('What is 2 + 2?')).toBeInTheDocument();
    expect(screen.getByText('A. 3')).toBeInTheDocument();
    expect(screen.getByText('B. 4')).toBeInTheDocument();
    expect(screen.getByText('C. 5')).toBeInTheDocument();
    expect(screen.getByText('D. 6')).toBeInTheDocument();
  });

  test('calls onOptionSelect when option is clicked', () => {
    const onOptionSelect = jest.fn();
    
    render(
      <QuestionCard
        question={mockQuestion}
        selectedOption={null}
        onOptionSelect={onOptionSelect}
      />
    );

    fireEvent.click(screen.getByText('B. 4'));
    expect(onOptionSelect).toHaveBeenCalledWith(1);
  });

  test('shows correct answer in result mode', () => {
    const onOptionSelect = jest.fn();
    
    render(
      <QuestionCard
        question={mockQuestion}
        selectedOption={0}
        onOptionSelect={onOptionSelect}
        showResult={true}
        correctAnswer={1}
      />
    );

    const correctOption = screen.getByText('B. 4').closest('button');
    const incorrectOption = screen.getByText('A. 3').closest('button');
    
    expect(correctOption).toHaveClass('bg-green-100');
    expect(incorrectOption).toHaveClass('bg-red-100');
  });
});
