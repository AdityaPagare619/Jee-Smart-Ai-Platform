import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import Login from '../../../frontend/src/pages/Login';
import { MemoryRouter } from 'react-router-dom';

describe('Login page', () => {
  it('renders inputs and disabled login button initially', () => {
    render(<MemoryRouter><Login /></MemoryRouter>);
    expect(screen.getByLabelText(/username/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /login/i })).toBeDisabled();
  });

  it('enables login button when both fields are filled', () => {
    render(<MemoryRouter><Login /></MemoryRouter>);
    fireEvent.change(screen.getByLabelText(/username/i), { target: { value: 'user' } });
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'pass' } });
    expect(screen.getByRole('button', { name: /login/i })).toBeEnabled();
  });
});
