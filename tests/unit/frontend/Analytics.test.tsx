import React from 'react';
import { render, screen } from '@testing-library/react';
import Analytics from '../../../frontend/src/pages/Analytics';
import { MemoryRouter } from 'react-router-dom';

jest.mock('../../../frontend/src/services/api', () => ({
  fetchAnalytics: () => Promise.resolve({ scoreDistribution: [1, 2, 3] }),
}));

describe('Analytics page', () => {
  it('displays Analytics overview header', async () => {
    render(<MemoryRouter><Analytics /></MemoryRouter>);
    expect(await screen.findByText(/analytics overview/i)).toBeInTheDocument();
  });

  it('renders chart container', async () => {
    render(<MemoryRouter><Analytics /></MemoryRouter>);
    expect(await screen.findByTestId('chart-container')).toBeInTheDocument();
  });
});
