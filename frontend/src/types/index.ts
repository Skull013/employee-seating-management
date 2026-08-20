export type UserRole = 'ADMIN' | 'EMPLOYEE';

export type SeatStatus = 'AVAILABLE' | 'ASSIGNED';

export type NotificationType = 'SEAT_ASSIGNMENT' | 'SEAT_CHANGE' | 'SEAT_UNASSIGNMENT';

export type AuditSource = 'ADMIN_UI' | 'AI_ASSISTANT';

export interface User {
  id: number;
  email: string;
  name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface SeatInfo {
  id: number;
  seat_number: string;
  floor: number;
  zone: string;
  status: SeatStatus;
}

export interface EmployeeInfo {
  id: number;
  name: string;
  email: string;
  department: string;
  designation: string;
}

export interface Employee {
  id: number;
  user_id: number;
  name: string;
  email: string;
  department: string;
  designation: string;
  current_seat: SeatInfo | null;
  is_active: boolean;
  created_at: string;
}

export interface Seat {
  id: number;
  seat_number: string;
  floor: number;
  zone: string;
  status: SeatStatus;
  employee: EmployeeInfo | null;
  assigned_at: string | null;
}

export interface Notification {
  id: number;
  employee_id: number;
  title: string;
  message: string;
  type: NotificationType;
  is_read: boolean;
  created_at: string;
}

export interface AuditLog {
  id: number;
  action: string;
  employee_name: string;
  from_seat: string | null;
  to_seat: string | null;
  performed_by: string;
  source: AuditSource;
  created_at: string;
}

export interface DashboardStats {
  total_employees: number;
  assigned_employees: number;
  unassigned_employees: number;
  total_seats: number;
  available_seats: number;
}

export interface AICommandResponse {
  success: boolean;
  message: string;
  data?: any;
  requires_confirmation: boolean;
  confirmation_data?: any;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}
