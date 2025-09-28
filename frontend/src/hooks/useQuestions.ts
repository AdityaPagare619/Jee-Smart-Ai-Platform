import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../services/apiClient';

export function useExamList() {
  return useQuery(['exams'], () => api.get('/exams').then(res => res.data));
}

export function useQuestion(examId: string, idx: number) {
  return useQuery(['question', examId, idx], () =>
    api.get(`/questions/select`, { params: { examId, idx } }).then(res => res.data)
  );
}

export function usePostBKT() {
  const qc = useQueryClient();
  return useMutation(
    data => api.post('/bkt', data),
    {
      onSuccess: () => qc.invalidateQueries(['question'])
    }
  );
}
