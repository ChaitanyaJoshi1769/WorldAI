import { Router, Request, Response, NextFunction } from 'express';
import { logger } from '../logger.js';
import { AuthenticatedRequest } from '../middleware/auth.js';
import { getServiceClient } from '../services/client.js';
import { config, ServiceConfig } from '../config.js';

export function createProxyRouter(
  basePath: string,
  serviceName: string,
  serviceConfig: ServiceConfig,
): Router {
  const router = Router();
  const client = getServiceClient(serviceName, serviceConfig);

  // Proxy all requests to the service
  router.all('*', async (req: AuthenticatedRequest, res: Response, next: NextFunction) => {
    try {
      const path = req.path.replace(new RegExp(`^${basePath}`), '') || '/';
      const headers: Record<string, string> = {};

      // Forward relevant headers
      if (req.headers['content-type']) {
        headers['content-type'] = req.headers['content-type'] as string;
      }

      // Forward auth token if available
      if (req.user?.token) {
        headers['authorization'] = `Bearer ${req.user.token}`;
      }

      // Forward request ID for tracing
      if (req.headers['x-request-id']) {
        headers['x-request-id'] = req.headers['x-request-id'] as string;
      } else {
        headers['x-request-id'] = req.id;
      }

      const { status, data, headers: responseHeaders } = await client.request(
        req.method,
        path,
        req.method !== 'GET' && req.method !== 'HEAD' ? req.body : undefined,
        headers,
      );

      // Copy relevant response headers
      const headersToForward = ['content-type', 'content-length', 'cache-control'];
      headersToForward.forEach((header) => {
        const value = responseHeaders[header];
        if (value) {
          res.setHeader(header, value);
        }
      });

      res.status(status).send(data);
    } catch (error) {
      logger.error(
        {
          service: serviceName,
          path: req.path,
          error,
        },
        'Proxy error',
      );

      res.status(503).json({
        code: 'SERVICE_UNAVAILABLE',
        message: `Service ${serviceName} is unavailable`,
      });
    }
  });

  return router;
}

export function setupProxyRoutes(app: any): void {
  // Auth service routes
  app.use('/api/v1/auth', createProxyRouter('/api/v1/auth', 'auth', config.services.auth));
  app.use('/api/v1/users', createProxyRouter('/api/v1/users', 'users', config.services.users));
  app.use(
    '/api/v1/organizations',
    createProxyRouter('/api/v1/organizations', 'organizations', config.services.organizations),
  );

  logger.info('Proxy routes configured');
}

export default { createProxyRouter, setupProxyRoutes };
