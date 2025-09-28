import React, { Suspense, lazy } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import LoadingSpinner from './components/LoadingSpinner';
import PrivateRoute from './components/PrivateRoute';

const Login = lazy(() => import('./pages/Login'));
const Dashboard = lazy(() => import('./pages/Dashboard'));
const QuestionViewer = lazy(() => import('./pages/QuestionViewer'));
const Analytics = lazy(() => import('./pages/Analytics'));
const TestInterface = lazy(() => import('./pages/TestInterface'));

export default function AppRoutes() {
  return (
    <Suspense fallback={<LoadingSpinner />}>
      <Routes>
        <Route path="/login" element={<Login />} />

        <Route
          path="/"
          element={
            <PrivateRoute>
              <Dashboard />
            </PrivateRoute>
          }
        />

        <Route
          path="/exam/:examId/question/:idx"
          element={
            <PrivateRoute>
              <QuestionViewer />
            </PrivateRoute>
          }
        />

        <Route
          path="/test/:examId"
          element={
            <PrivateRoute>
              <TestInterface />
            </PrivateRoute>
          }
        />

        <Route
          path="/analytics"
          element={
            <PrivateRoute>
              <Analytics />
            </PrivateRoute>
          }
        />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
