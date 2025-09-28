/** @jest-environment jsdom */
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import App from '../../frontend/src/App';
import { MemoryRouter } from 'react-router-dom';
import { rest } from 'msw';
import { setupServer } from 'msw/node';

const server = setupServer(
  rest.post('/api/login', (_req, res, ctx) =>
    res(ctx.json({ token: 'abc' }))
  ),
  rest.get('/api/dashboard', (_req, res, ctx) =>
    res(ctx.json({ exams: [{ id: '1', title: 'E1' }] }))
  ),
  rest.get('/api/questions/1', (_req, res, ctx) =>
    res(ctx.json([{ question_id: 'q1', stem_text: 'Q?', options: ['X'] }]))
  ),
  rest.post('/api/answers', (_req, res, ctx) =>
    res(ctx.status(200))
  )
);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

it('full user flow: login → dashboard → take test → redirect to results', async () => {
  render(
    <MemoryRouter initialEntries={['/login']}>
      <App />
    </MemoryRouter>
  );

  // Login
  fireEvent.change(screen.getByLabelText(/username/i), { target: { value: 'u' } });
  fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'p' } });
  fireEvent.click(screen.getByRole('button', { name: /login/i }));
  await waitFor(() => screen.getByText(/available exams/i));

  // Start Test
  fireEvent.click(screen.getByText('E1'));
  await waitFor(() => screen.getByText(/question 1 of 1/i));

  // Submit and redirect
  fireEvent.click(screen.getByText('X'));
  fireEvent.click(screen.getByRole('button', { name: /submit/i }));
  await waitFor(() =>
    expect(window.location.pathname).toMatch(/\/results\/1/)
  );
});
