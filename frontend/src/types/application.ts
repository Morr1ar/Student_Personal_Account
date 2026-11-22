// new — в обработке, done — выполнено, rejected — отклонено, archive — архив
export type ApplicationStatus = 'new' | 'done' | 'rejected' | 'archive';

export interface Application {
  id: string;
  number: string;
  createdAt: string; // ISO
  updatedAt: string; // ISO
  type: string;
  status: ApplicationStatus;
  response: string;
}
