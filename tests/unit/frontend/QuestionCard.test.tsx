import { render, screen, fireEvent } from '@testing-library/react';
import QuestionCard from '../../frontend/src/components/QuestionCard';

const mockOptions = ['Option A', 'Option B', 'Option C', 'Option D'];

describe('QuestionCard', () => {
  test('renders all options', () => {
    const onSelect = jest.fn();
    render(
      <QuestionCard 
        options={mockOptions} 
        selected={null} 
        onSelect={onSelect} 
      />
    );
    
    mockOptions.forEach((option, index) => {
      expect(screen.getByText(option)).toBeInTheDocument();
    });
  });

  test('handles option selection', () => {
    const onSelect = jest.fn();
    render(
      <QuestionCard 
        options={mockOptions} 
        selected={null} 
        onSelect={onSelect} 
      />
    );
    
    fireEvent.click(screen.getByText('Option B'));
    expect(onSelect).toHaveBeenCalledWith(1);
  });

  test('shows selected option', () => {
    const onSelect = jest.fn();
    render(
      <QuestionCard 
        options={mockOptions} 
        selected={2} 
        onSelect={onSelect} 
      />
    );
    
    const selectedButton = screen.getByRole('button', { name: /Option C/i });
    expect(selectedButton).toHaveClass('bg-blue-600');
  });
});
