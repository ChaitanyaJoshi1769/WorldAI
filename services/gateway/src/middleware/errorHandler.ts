import { Request, Response, NextFunction } from 'express';
import { logger } from '../logger.js';

export interface ApiError extends Error {
  status?: number;
  code?: string;
  details?: any;
}

/**
 * Global error handler middleware.
 * Must be registered last.
 */
export function errorHandler(err: ApiError, req: Request, res: Response, next: NextFunction) {
  const status = err.status || 500;
  const code = err.code || 'INTERNAL_SERVER_ERROR';
  const message = err.message || 'An unexpected error occurred';

  logger.error(
    {
      status,
      code,
      path: req.path,
      method: req.method,
      error: err,
    },
    'Request error',
  );

  return res.status(status).json({
    code,
    message,
    ...(process.env.NODE_ENV === 'development' && { details: err.details }),
  });
}

/**
 * 404 handler middleware.
 */
export function notFoundHandler(req: Request, res: Response, next: NextFunction) {
  logger.warn({ path: req.path, method: req.method }, 'Not found');
  return res.status(404).json({
    code: 'NOT_FOUND',
    message: `Route ${req.method} ${req.path} not found`,
  });
}

export default { errorHandler, notFoundHandler };
