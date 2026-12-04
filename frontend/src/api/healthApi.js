import { request } from './httpClient';

export function fetchHealth() {
  return request('/api/health');
}
