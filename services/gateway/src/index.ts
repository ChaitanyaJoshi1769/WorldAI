import express, { Express, Request, Response } from 'express';
import helmet from 'helmet';
import cors from 'cors';
import rateLimit from 'express-rate-limit';
import { v4 as uuidv4 } from 'uuid';
import { config } from './config.js';
import { logger, httpLogger } from './logger.js';
import { optionalAuth } from './middleware/auth.js';
import { errorHandler, notFoundHandler } from './middleware/errorHandler.js';
import { setupProxyRoutes } from './routes/proxy.js';

function createApp(): Express {
  const app = express();

  // Middleware: Request ID
  app.use((req: Request, res: Response, next) => {
    req.id = req.headers['x-request-id'] as string || uuidv4();
    next();
  });

  // Middleware: HTTP Logging
  app.use(httpLogger);

  // Middleware: Security
  app.use(helmet());

  // Middleware: CORS
  app.use(cors({
    origin: config.CORS_ORIGINS,
    credentials: true,
  }));

  // Middleware: Body parsing
  app.use(express.json({ limit: '50mb' }));
  app.use(express.urlencoded({ limit: '50mb', extended: true }));

  // Middleware: Rate limiting
  if (config.RATE_LIMIT_ENABLED) {
    const limiter = rateLimit({
      windowMs: config.RATE_LIMIT_WINDOW_MS,
      max: config.RATE_LIMIT_MAX_REQUESTS,
      message: 'Too many requests, please try again later.',
      standardHeaders: true,
      legacyHeaders: false,
    });
    app.use(limiter);
  }

  // Middleware: Optional authentication
  app.use(optionalAuth);

  // Health check endpoint
  app.get('/health', (req: Request, res: Response) => {
    res.json({
      status: 'healthy',
      service: 'atlas-gateway',
      version: process.env.npm_package_version || '0.1.0',
      timestamp: new Date().toISOString(),
    });
  });

  // Root endpoint
  app.get('/', (req: Request, res: Response) => {
    res.json({
      service: 'atlas-gateway',
      version: process.env.npm_package_version || '0.1.0',
      description: 'API Gateway for Atlas Worlds',
      timestamp: new Date().toISOString(),
    });
  });

  // Setup proxy routes to backend services
  setupProxyRoutes(app);

  // Error handling: 404
  app.use(notFoundHandler);

  // Error handling: Global error handler
  app.use(errorHandler);

  return app;
}

async function main(): Promise<void> {
  const app = createApp();

  app.listen(config.PORT, config.HOST, () => {
    logger.info(
      { host: config.HOST, port: config.PORT, env: config.NODE_ENV },
      'Atlas Gateway started',
    );
  });

  // Graceful shutdown
  process.on('SIGTERM', () => {
    logger.info('SIGTERM received, shutting down gracefully');
    process.exit(0);
  });

  process.on('SIGINT', () => {
    logger.info('SIGINT received, shutting down gracefully');
    process.exit(0);
  });
}

main().catch((error) => {
  logger.error(error, 'Fatal error');
  process.exit(1);
});

export default createApp;
