export type ApplicationStatus = 'new' | 'processed' | 'done' | 'archive';

export interface Application {
  id: string;
  number: string;
  createdAt: string; // ISO
  updatedAt: string; // ISO
  type: string;
  status: ApplicationStatus;
  response: string;
}
