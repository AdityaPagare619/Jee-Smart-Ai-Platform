import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import QuestionViewer from '../../../frontend/src/pages/QuestionViewer';
import { MemoryRouter, Route, Routes } from 'react-router-dom';

jest.mock('../../../frontend/src/services/api', () => ({
  fetchQuestionByIndex: () =>
    Promise.resolve({ question_id: 'q1', stem_text: 'What?', options: ['A', 'B'] }),
}));

describe('QuestionViewer page', () => {
  it('renders question stem and options', async () => {
    render(
      <MemoryRouter initialEntries={['/exam/1/question/0']}>
        <Routes>
          <Route path="/exam/:examId/question/:idx" element={<QuestionViewer />} />
        </Routes>
      </MemoryRouter>
    );
    expect(await screen.findByText('What?')).toBeInTheDocument();
    expect(screen.getByText('A')).toBeInTheDocument();
    expect(screen.getByText('B')).toBeInTheDocument();
  });

  it('shows loading on next click', async () => {
    render(
      <MemoryRouter initialEntries={['/exam/1/question/0']}>
        <Routes><Route path="/exam/:examId/question/:idx" element={<QuestionViewer />} /></Routes>
      </MemoryRouter>
    );
    const nextBtn = await screen.findByRole('button', { name: /next/i });
    fireEvent.click(nextBtn);
    expect(screen.getByText(/loading/i)).toBeInTheDocument();
  });
});
