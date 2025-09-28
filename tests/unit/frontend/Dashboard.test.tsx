import React from 'react';
import { render, screen } from '@testing-library/react';
import Dashboard from '../../../frontend/src/pages/Dashboard';
import { MemoryRouter } from 'react-router-dom';

jest.mock('../../../frontend/src/services/api', () => ({
  fetchDashboard: () => Promise.resolve({ exams: [{ id: '1', title: 'Exam 1' }] }),
}));

describe('Dashboard page', () => {
  it('shows "Available Exams" heading', async () => {
    render(<MemoryRouter><Dashboard /></MemoryRouter>);
    expect(await screen.findByText(/available exams/i)).toBeInTheDocument();
  });

  it('renders exam list items', async () => {
    render(<MemoryRouter><Dashboard /></MemoryRouter>);
    expect(await screen.findByText('Exam 1')).toBeInTheDocument();
  });
});
