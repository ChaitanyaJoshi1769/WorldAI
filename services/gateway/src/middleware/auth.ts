import { Request, Response, NextFunction } from 'express';
import { logger } from '../logger.js';

export interface AuthenticatedRequest extends Request {
  user?: {
    id: string;
    token: string;
  };
}

/**
 * Extract JWT token from Authorization header.
 * Expected format: Bearer <token>
 */
export function extractToken(req: Request): string | null {
  const authHeader = req.headers.authorization;
  if (!authHeader) return null;

  const parts = authHeader.split(' ');
  if (parts.length !== 2 || parts[0].toLowerCase() !== 'bearer') return null;

  return parts[1];
}

/**
 * Middleware to extract and attach token to request.
 * Does not require authentication (optional).
 */
export function optionalAuth(req: AuthenticatedRequest, res: Response, next: NextFunction) {
  const token = extractToken(req);
  if (token) {
    req.user = { id: '', token };
  }
  next();
}

/**
 * Middleware to require authentication.
 */
export function requireAuth(req: AuthenticatedRequest, res: Response, next: NextFunction) {
  const token = extractToken(req);
  if (!token) {
    logger.warn({ path: req.path }, 'Missing authentication token');
    return res.status(401).json({
      code: 'UNAUTHORIZED',
      message: 'Authentication token required',
    });
  }

  req.user = { id: '', token };
  next();
}

export default { extractToken, optionalAuth, requireAuth };
