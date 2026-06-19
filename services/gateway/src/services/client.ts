import axios, { AxiosInstance, AxiosError, AxiosResponse } from 'axios';
import pRetry from 'p-retry';
import { logger } from '../logger.js';
import { ServiceConfig } from '../config.js';

export class ServiceClient {
  private client: AxiosInstance;
  private config: ServiceConfig;

  constructor(config: ServiceConfig) {
    this.config = config;
    this.client = axios.create({
      baseURL: config.url,
      timeout: config.timeout,
      validateStatus: () => true,
    });
  }

  async request<T = any>(
    method: string,
    path: string,
    data?: any,
    headers?: Record<string, string>,
  ): Promise<{ status: number; data: T; headers: Record<string, any> }> {
    const retryFn = async () => {
      try {
        const response = await this.client({
          method,
          url: path,
          data,
          headers,
        });

        if (response.status >= 500) {
          throw new Error(`Service error: ${response.status}`);
        }

        logger.debug(
          { service: this.config.name, method, path, status: response.status },
          'Service request completed',
        );

        return {
          status: response.status,
          data: response.data as T,
          headers: response.headers,
        };
      } catch (error) {
        logger.error(
          { service: this.config.name, method, path, error },
          'Service request error',
        );
        throw error;
      }
    };

    return pRetry(retryFn, {
      retries: this.config.retries,
      minTimeout: 100,
    });
  }

  async get<T = any>(path: string, headers?: Record<string, string>) {
    return this.request<T>('GET', path, undefined, headers);
  }

  async post<T = any>(path: string, data?: any, headers?: Record<string, string>) {
    return this.request<T>('POST', path, data, headers);
  }

  async patch<T = any>(path: string, data?: any, headers?: Record<string, string>) {
    return this.request<T>('PATCH', path, data, headers);
  }

  async delete<T = any>(path: string, headers?: Record<string, string>) {
    return this.request<T>('DELETE', path, undefined, headers);
  }
}

// Create client instances for each service
const clients: Record<string, ServiceClient> = {};

export function getServiceClient(serviceName: string, serviceConfig: ServiceConfig): ServiceClient {
  if (!clients[serviceName]) {
    clients[serviceName] = new ServiceClient(serviceConfig);
  }
  return clients[serviceName];
}

export default { ServiceClient, getServiceClient };
