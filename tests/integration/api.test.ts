import { rest } from 'msw';
import { setupServer } from 'msw/node';
import { fetchQuestion, submitAnswer } from '../../frontend/src/services/api';

const server = setupServer(
  rest.get('/api/questions/1', (_req, res, ctx) =>
    res(ctx.json([{ question_id: 'q1' }]))
  ),
  rest.post('/api/answers', (_req, res, ctx) =>
    res(ctx.status(200))
  )
);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

describe('API integration tests', () => {
  it('fetchQuestion returns an array of questions', async () => {
    const list = await fetchQuestion('1');
    expect(list).toHaveLength(1);
    expect(list[0].question_id).toBe('q1');
  });

  it('submitAnswer posts successfully', async () => {
    await expect(
      submitAnswer({ exam_id: '1', question_id: 'q1', selected: 'A' })
    ).resolves.toBeUndefined();
  });
});
