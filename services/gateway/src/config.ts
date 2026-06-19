import dotenv from 'dotenv';

dotenv.config();

export interface ServiceConfig {
  name: string;
  url: string;
  timeout: number;
  retries: number;
}

export const config = {
  // Server
  NODE_ENV: process.env.NODE_ENV || 'development',
  PORT: parseInt(process.env.PORT || '8000', 10),
  HOST: process.env.HOST || '0.0.0.0',

  // Logging
  LOG_LEVEL: process.env.LOG_LEVEL || 'info',

  // Services
  services: {
    auth: {
      name: 'auth',
      url: process.env.AUTH_SERVICE_URL || 'http://localhost:8001',
      timeout: 30000,
      retries: 2,
    } as ServiceConfig,
    users: {
      name: 'users',
      url: process.env.USERS_SERVICE_URL || 'http://localhost:8002',
      timeout: 30000,
      retries: 2,
    } as ServiceConfig,
    organizations: {
      name: 'organizations',
      url: process.env.ORGANIZATIONS_SERVICE_URL || 'http://localhost:8003',
      timeout: 30000,
      retries: 2,
    } as ServiceConfig,
  },

  // CORS
  CORS_ORIGINS: (process.env.CORS_ORIGINS || 'http://localhost:3000,http://localhost:3001').split(','),

  // Rate Limiting
  RATE_LIMIT_ENABLED: process.env.RATE_LIMIT_ENABLED !== 'false',
  RATE_LIMIT_WINDOW_MS: parseInt(process.env.RATE_LIMIT_WINDOW_MS || '60000', 10),
  RATE_LIMIT_MAX_REQUESTS: parseInt(process.env.RATE_LIMIT_MAX_REQUESTS || '1000', 10),

  // JWT
  JWT_ALGORITHMS: ['HS256', 'RS256'],

  // Health Check
  HEALTH_CHECK_ENABLED: process.env.HEALTH_CHECK_ENABLED !== 'false',
  HEALTH_CHECK_INTERVAL_MS: parseInt(process.env.HEALTH_CHECK_INTERVAL_MS || '30000', 10),
};

export default config;
