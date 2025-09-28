module.exports = {
    projects: [
      {
        displayName: 'frontend',
        testMatch: ['<rootDir>/frontend/**/*.test.{js,ts,tsx}'],
        testEnvironment: 'jsdom',
        setupFilesAfterEnv: ['<rootDir>/tests/frontend/setupTests.ts'],
        moduleNameMapping: {
          '\\.(css|less|scss|sass)$': 'identity-obj-proxy',
        },
        transform: {
          '^.+\\.(ts|tsx)$': 'ts-jest',
        },
      },
      {
        displayName: 'backend',
        testMatch: ['<rootDir>/backend/**/*_test.go'],
        runner: '@jest-runner/go',
      },
    ],
  };
  