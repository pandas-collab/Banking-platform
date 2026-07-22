import { format, subDays, addDays } from 'date-fns';

// User roles enum for type safety
export enum UserRole {
  CUSTOMER = 'Customer',
  EMPLOYEE = 'Employee',
  MANAGER = 'Manager',
  ADMIN = 'Admin'
}

// Account types enum
export enum AccountType {
  SAVINGS = 'Savings',
  CURRENT = 'Current',
  FIXED_DEPOSIT = 'Fixed Deposit',
  SALARY = 'Salary'
}

// Transaction types enum
export enum TransactionType {
  CREDIT = 'Credit',
  DEBIT = 'Debit',
  TRANSFER = 'Transfer',
  PAYMENT = 'Payment',
  WITHDRAWAL = 'Withdrawal',
  DEPOSIT = 'Deposit'
}

// Transaction status enum
export enum TransactionStatus {
  PENDING = 'Pending',
  COMPLETED = 'Completed',
  FAILED = 'Failed',
  CANCELLED = 'Cancelled'
}

// Card types enum
export enum CardType {
  DEBIT = 'Debit',
  CREDIT = 'Credit',
  PREPAID = 'Prepaid'
}

// Card status enum
export enum CardStatus {
  ACTIVE = 'Active',
  BLOCKED = 'Blocked',
  EXPIRED = 'Expired',
  PENDING = 'Pending'
}

// Loan types enum
export enum LoanType {
  PERSONAL = 'Personal',
  HOME = 'Home',
  VEHICLE = 'Vehicle',
  EDUCATION = 'Education',
  BUSINESS = 'Business'
}

// Loan status enum
export enum LoanStatus {
  PENDING = 'Pending',
  APPROVED = 'Approved',
  ACTIVE = 'Active',
  CLOSED = 'Closed',
  DEFAULTED = 'Defaulted'
}

// Notification types enum
export enum NotificationType {
  TRANSACTION = 'Transaction',
  SECURITY = 'Security',
  PROMOTIONAL = 'Promotional',
  SYSTEM = 'System'
}

// Type definitions
export interface User {
  id: string;
  email: string;
  firstName: string;
  lastName: string;
  role: UserRole;
  phone: string;
  isVerified: boolean;
  lastLogin: Date | null;
  createdAt: Date;
  profileImage?: string;
}

export interface Customer {
  id: string;
  userId: string;
  customerNumber: string;
  dateOfBirth: Date;
  address: string;
  city: string;
  state: string;
  pincode: string;
  panNumber: string;
  aadharNumber: string;
  kycStatus: 'Pending' | 'Verified' | 'Rejected';
  createdAt: Date;
}

export interface Account {
  id: string;
  customerId: string;
  accountNumber: string;
  accountType: AccountType;
  balance: number;
  isActive: boolean;
  openedAt: Date;
  interestRate?: number;
  minimumBalance: number;
}

export interface Transaction {
  id: string;
  accountId: string;
  type: TransactionType;
  amount: number;
  description: string;
  status: TransactionStatus;
  createdAt: Date;
  completedAt: Date | null;
  referenceNumber: string;
  fromAccount?: string;
  toAccount?: string;
  balance: number;
}

export interface Card {
  id: string;
  accountId: string;
  cardNumber: string;
  cardType: CardType;
  status: CardStatus;
  expiryDate: Date;
  issuedAt: Date;
  cardHolderName: string;
  cvv: string;
  dailyLimit: number;
  monthlyLimit: number;
}

export interface Beneficiary {
  id: string;
  customerId: string;
  name: string;
  accountNumber: string;
  bankName: string;
  ifscCode: string;
  nickname: string;
  isVerified: boolean;
  createdAt: Date;
}

export interface Loan {
  id: string;
  customerId: string;
  loanType: LoanType;
  principal: number;
  interestRate: number;
  tenure: number;
  emi: number;
  status: LoanStatus;
  appliedAt: Date;
  approvedAt: Date | null;
  disbursedAt: Date | null;
  nextEmiDate: Date | null;
  outstandingAmount: number;
}

export interface Notification {
  id: string;
  userId: string;
  type: NotificationType;
  title: string;
  message: string;
  isRead: boolean;
  createdAt: Date;
  actionUrl?: string;
}

// Mock data generators
const generateId = () => Math.random().toString(36).substring(2) + Date.now().toString(36);

const getRandomDate = (daysBack: number) => subDays(new Date(), Math.floor(Math.random() * daysBack));

const getRandomFutureDate = (daysAhead: number) => addDays(new Date(), Math.floor(Math.random() * daysAhead));

// Mock Users
export const mockUsers: User[] = [
  {
    id: 'usr_001',
    email: 'priya.sharma@email.com',
    firstName: 'Priya',
    lastName: 'Sharma',
    role: UserRole.CUSTOMER,
    phone: '+91 98765 43210',
    isVerified: true,
    lastLogin: getRandomDate(7),
    createdAt: getRandomDate(365),
    profileImage: 'https://images.unsplash.com/photo-1494790108755-2616b612b47c'
  },
  {
    id: 'usr_002',
    email: 'rajesh.kumar@email.com',
    firstName: 'Rajesh',
    lastName: 'Kumar',
    role: UserRole.CUSTOMER,
    phone: '+91 87654 32109',
    isVerified: true,
    lastLogin: getRandomDate(3),
    createdAt: getRandomDate(300),
  },
  {
    id: 'usr_003',
    email: 'sarah.johnson@email.com',
    firstName: 'Sarah',
    lastName: 'Johnson',
    role: UserRole.CUSTOMER,
    phone: '+91 76543 21098',
    isVerified: false,
    lastLogin: null,
    createdAt: getRandomDate(30),
  },
  {
    id: 'usr_004',
    email: 'amit.patel@email.com',
    firstName: 'Amit',
    lastName: 'Patel',
    role: UserRole.EMPLOYEE,
    phone: '+91 65432 10987',
    isVerified: true,
    lastLogin: getRandomDate(1),
    createdAt: getRandomDate(200),
  },
  {
    id: 'usr_005',
    email: 'meera.reddy@email.com',
    firstName: 'Meera',
    lastName: 'Reddy',
    role: UserRole.CUSTOMER,
    phone: '+91 54321 09876',
    isVerified: true,
    lastLogin: getRandomDate(5),
    createdAt: getRandomDate(180),
  },
  {
    id: 'usr_006',
    email: 'david.wilson@email.com',
    firstName: 'David',
    lastName: 'Wilson',
    role: UserRole.MANAGER,
    phone: '+91 43210 98765',
    isVerified: true,
    lastLogin: getRandomDate(2),
    createdAt: getRandomDate(400),
  },
  {
    id: 'usr_007',
    email: 'anita.gupta@email.com',
    firstName: 'Anita',
    lastName: 'Gupta',
    role: UserRole.CUSTOMER,
    phone: '+91 32109 87654',
    isVerified: true,
    lastLogin: getRandomDate(10),
    createdAt: getRandomDate(250),
  },
  {
    id: 'usr_008',
    email: 'ravi.singh@email.com',
    firstName: 'Ravi',
    lastName: 'Singh',
    role: UserRole.CUSTOMER,
    phone: '+91 21098 76543',
    isVerified: true,
    lastLogin: getRandomDate(4),
    createdAt: getRandomDate(150),
  },
  {
    id: 'usr_009',
    email: 'admin@bank.com',
    firstName: 'System',
    lastName: 'Administrator',
    role: UserRole.ADMIN,
    phone: '+91 10987 65432',
    isVerified: true,
    lastLogin: getRandomDate(1),
    createdAt: getRandomDate(500),
  },
  {
    id: 'usr_010',
    email: 'kavya.nair@email.com',
    firstName: 'Kavya',
    lastName: 'Nair',
    role: UserRole.CUSTOMER,
    phone: '+91 09876 54321',
    isVerified: true,
    lastLogin: getRandomDate(6),
    createdAt: getRandomDate(90),
  }
];

// Mock Customers
export const mockCustomers: Customer[] = [
  {
    id: 'cust_001',
    userId: 'usr_001',
    customerNumber: 'CUST0000001',
    dateOfBirth: new Date('1990-05-15'),
    address: '123 MG Road, Sector 14',
    city: 'Mumbai',
    state: 'Maharashtra',
    pincode: '400001',
    panNumber: 'ABCDE1234F',
    aadharNumber: '1234 5678 9012',
    kycStatus: 'Verified',
    createdAt: getRandomDate(365),
  },
  {
    id: 'cust_002',
    userId: 'usr_002',
    customerNumber: 'CUST0000002',
    dateOfBirth: new Date('1985-08-22'),
    address: '456 Brigade Road',
    city: 'Bangalore',
    state: 'Karnataka',
    pincode: '560025',
    panNumber: 'FGHIJ5678K',
    aadharNumber: '2345 6789 0123',
    kycStatus: 'Verified',
    createdAt: getRandomDate(300),
  },
  {
    id: 'cust_003',
    userId: 'usr_003',
    customerNumber: 'CUST0000003',
    dateOfBirth: new Date('1992-12-10'),
    address: '789 Park Street',
    city: 'Delhi',
    state: 'Delhi',
    pincode: '110001',
    panNumber: 'KLMNO9012P',
    aadharNumber: '3456 7890 1234',
    kycStatus: 'Pending',
    createdAt: getRandomDate(30),
  },
  {
    id: 'cust_004',
    userId: 'usr_005',
    customerNumber: 'CUST0000004',
    dateOfBirth: new Date('1988-03-18'),
    address: '321 Jubilee Hills',
    city: 'Hyderabad',
    state: 'Telangana',
    pincode: '500033',
    panNumber: 'PQRST3456U',
    aadharNumber: '4567 8901 2345',
    kycStatus: 'Verified',
    createdAt: getRandomDate(180),
  },
  {
    id: 'cust_005',
    userId: 'usr_007',
    customerNumber: 'CUST0000005',
    dateOfBirth: new Date('1995-07-25'),
    address: '654 Anna Salai',
    city: 'Chennai',
    state: 'Tamil Nadu',
    pincode: '600002',
    panNumber: 'VWXYZ7890A',
    aadharNumber: '5678 9012 3456',
    kycStatus: 'Verified',
    createdAt: getRandomDate(250),
  },
  {
    id: 'cust_006',
    userId: 'usr_008',
    customerNumber: 'CUST0000006',
    dateOfBirth: new Date('1987-11-05'),
    address: '987 Civil Lines',
    city: 'Pune',
    state: 'Maharashtra',
    pincode: '411001',
    panNumber: 'BCDEF4567G',
    aadharNumber: '6789 0123 4567',
    kycStatus: 'Verified',
    createdAt: getRandomDate(150),
  },
  {
    id: 'cust_007',
    userId: 'usr_010',
    customerNumber: 'CUST0000007',
    dateOfBirth: new Date('1993-09-12'),
    address: '147 Marine Drive',
    city: 'Kochi',
    state: 'Kerala',
    pincode: '682001',
    panNumber: 'HIJKL8901M',
    aadharNumber: '7890 1234 5678',
    kycStatus: 'Verified',
    createdAt: getRandomDate(90),
  }
];

// Mock Accounts
export const mockAccounts: Account[] = [
  {
    id: 'acc_001',
    customerId: 'cust_001',
    accountNumber: '1234567890123456',
    accountType: AccountType.SAVINGS,
    balance: 145280.50,
    isActive: true,
    openedAt: getRandomDate(365),
    interestRate: 4.0,
    minimumBalance: 5000,
  },
  {
    id: 'acc_002',
    customerId: 'cust_002',
    accountNumber: '2345678901234567',
    accountType: AccountType.CURRENT,
    balance: 89450.75,
    isActive: true,
    openedAt: getRandomDate(300),
    minimumBalance: 10000,
  },
  {
    id: 'acc_003',
    customerId: 'cust_003',
    accountNumber: '3456789012345678',
    accountType: AccountType.SAVINGS,
    balance: 23150.00,
    isActive: false,
    openedAt: getRandomDate(30),
    interestRate: 4.0,
    minimumBalance: 5000,
  },
  {
    id: 'acc_004',
    customerId: 'cust_004',
    accountNumber: '4567890123456789',
    accountType: AccountType.SALARY,
    balance: 67890.25,
    isActive: true,
    openedAt: getRandomDate(180),
    interestRate: 3.5,
    minimumBalance: 1000,
  },
  {
    id: 'acc_005',
    customerId: 'cust_005',
    accountNumber: '5678901234567890',
    accountType: AccountType.FIXED_DEPOSIT,
    balance: 250000.00,
    isActive: true,
    openedAt: getRandomDate(250),
    interestRate: 6.5,
    minimumBalance: 100000,
  },
  {
    id: 'acc_006',
    customerId: 'cust_001',
    accountNumber: '6789012345678901',
    accountType: AccountType.CURRENT,
    balance: 34560.80,
    isActive: true,
    openedAt: getRandomDate(200),
    minimumBalance: 10000,
  },
  {
    id: 'acc_007',
    customerId: 'cust_006',
    accountNumber: '7890123456789012',
    accountType: AccountType.SAVINGS,
    balance: 98765.40,
    isActive: true,
    openedAt: getRandomDate(150),
    interestRate: 4.0,
    minimumBalance: 5000,
  },
  {
    id: 'acc_008',
    customerId: 'cust_007',
    accountNumber: '8901234567890123',
    accountType: AccountType.SAVINGS,
    balance: 56780.90,
    isActive: true,
    openedAt: getRandomDate(90),
    interestRate: 4.0,
    minimumBalance: 5000,
  }
];

// Mock Transactions
export const mockTransactions: Transaction[] = [
  {
    id: 'txn_001',
    accountId: 'acc_001',
    type: TransactionType.CREDIT,
    amount: 15000.00,
    description: 'Salary Credit',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(5),
    completedAt: getRandomDate(5),
    referenceNumber: 'REF001234567',
    balance: 145280.50,
  },
  {
    id: 'txn_002',
    accountId: 'acc_001',
    type: TransactionType.DEBIT,
    amount: 2500.00,
    description: 'ATM Withdrawal',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(10),
    completedAt: getRandomDate(10),
    referenceNumber: 'REF001234568',
    balance: 130280.50,
  },
  {
    id: 'txn_003',
    accountId: 'acc_002',
    type: TransactionType.TRANSFER,
    amount: 5000.00,
    description: 'Fund Transfer to Priya Sharma',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(3),
    completedAt: getRandomDate(3),
    referenceNumber: 'REF001234569',
    fromAccount: '2345678901234567',
    toAccount: '1234567890123456',
    balance: 89450.75,
  },
  {
    id: 'txn_004',
    accountId: 'acc_001',
    type: TransactionType.PAYMENT,
    amount: 1200.00,
    description: 'Electricity Bill Payment',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(7),
    completedAt: getRandomDate(7),
    referenceNumber: 'REF001234570',
    balance: 129080.50,
  },
  {
    id: 'txn_005',
    accountId: 'acc_004',
    type: TransactionType.CREDIT,
    amount: 45000.00,
    description: 'Salary Credit - Monthly',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(2),
    completedAt: getRandomDate(2),
    referenceNumber: 'REF001234571',
    balance: 67890.25,
  },
  {
    id: 'txn_006',
    accountId: 'acc_007',
    type: TransactionType.DEBIT,
    amount: 800.00,
    description: 'Online Shopping - Amazon',
    status: TransactionStatus.PENDING,
    createdAt: getRandomDate(1),
    completedAt: null,
    referenceNumber: 'REF001234572',
    balance: 98765.40,
  },
  {
    id: 'txn_007',
    accountId: 'acc_008',
    type: TransactionType.DEPOSIT,
    amount: 10000.00,
    description: 'Cash Deposit',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(15),
    completedAt: getRandomDate(15),
    referenceNumber: 'REF001234573',
    balance: 56780.90,
  },
  {
    id: 'txn_008',
    accountId: 'acc_006',
    type: TransactionType.DEBIT,
    amount: 3500.00,
    description: 'Insurance Premium',
    status: TransactionStatus.FAILED,
    createdAt: getRandomDate(4),
    completedAt: null,
    referenceNumber: 'REF001234574',
    balance: 34560.80,
  },
  {
    id: 'txn_009',
    accountId: 'acc_005',
    type: TransactionType.CREDIT,
    amount: 50000.00,
    description: 'Fixed Deposit Maturity',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(20),
    completedAt: getRandomDate(20),
    referenceNumber: 'REF001234575',
    balance: 250000.00,
  },
  {
    id: 'txn_010',
    accountId: 'acc_002',
    type: TransactionType.WITHDRAWAL,
    amount: 15000.00,
    description: 'Branch Withdrawal',
    status: TransactionStatus.COMPLETED,
    createdAt: getRandomDate(8),
    completedAt: getRandomDate(8),
    referenceNumber: 'REF001234576',
    balance: 84450.75,
  }
];

// Mock Cards
export const mockCards: Card[] = [
  {
    id: 'card_001',
    accountId: 'acc_001',
    cardNumber: '4532 1234 5678 9012',
    cardType: CardType.DEBIT,
    status: CardStatus.ACTIVE,
    expiryDate: getRandomFutureDate(1095),
    issuedAt: getRandomDate(365),
    cardHolderName: 'PRIYA SHARMA',
    cvv: '123',
    dailyLimit: 50000,
    monthlyLimit: 200000,
  },
  {
    id: 'card_002',
    accountId: 'acc_002',
    cardNumber: '5432 2345 6789 0123',
    cardType: CardType.CREDIT,
    status: CardStatus.ACTIVE,
    expiryDate: getRandomFutureDate(1460),
    issuedAt: getRandomDate(300),
    cardHolderName: 'RAJESH KUMAR',
    cvv: '456',
    dailyLimit: 100000,
    monthlyLimit: 500000,
  },
  {
    id: 'card_003',
    accountId: 'acc_004',
    cardNumber: '4532 3456 7890 1234',
    cardType: CardType.DEBIT,
    status: CardStatus.BLOCKED,
    expiryDate: getRandomFutureDate(730),
    issuedAt: getRandomDate(180),
    cardHolderName: 'MEERA REDDY',
    cvv: '789',
    dailyLimit: 25000,
    monthlyLimit: 100000,
  },
  {
    id: 'card_004',
    accountId: 'acc_007',
    cardNumber: '5432 4567 8901 2345',
    cardType: CardType.CREDIT,
    status: CardStatus.PENDING,
    expiryDate: getRandomFutureDate(1095),
    issuedAt: getRandomDate(150),
    cardHolderName: 'RAVI SINGH',
    cvv: '012',
    dailyLimit: 75000,
    monthlyLimit: 300000,
  },
  {
    id: 'card_005',
    accountId: 'acc_008',
    cardNumber: '4532 5678 9012 3456',
    cardType: CardType.DEBIT,
    status: CardStatus.ACTIVE,
    expiryDate: getRandomFutureDate(1095),
    issuedAt: getRandomDate(90),
    cardHolderName: 'KAVYA NAIR',
    cvv: '345',
    dailyLimit: 30000,
    monthlyLimit: 150000,
  },
  {
    id: 'card_006',
    accountId: 'acc_006',
    cardNumber: '6011 6789 0123 4567',
    cardType: CardType.PREPAID,
    status: CardStatus.ACTIVE,
    expiryDate: getRandomFutureDate(730),
    issuedAt: getRandomDate(200),
    cardHolderName: 'PRIYA SHARMA',
    cvv: '678',
    dailyLimit: 20000,
    monthlyLimit: 80000,
  }
];

// Mock Beneficiaries
export const mockBeneficiaries: Beneficiary[] = [
  {
    id: 'ben_001',
    customerId: 'cust_001',
    name: 'Rajesh Kumar',
    accountNumber: '2345678901234567',
    bankName: 'State Bank of India',
    ifscCode: 'SBIN0001234',
    nickname: 'Raj',
    isVerified: true,
    createdAt: getRandomDate(200),
  },
  {
    id: 'ben_002',
    customerId: 'cust_001',
    name: 'Meera Reddy',
    accountNumber: '4567890123456789',
    bankName: 'HDFC Bank',
    ifscCode: 'HDFC0001234',
    nickname: 'Meera',
    isVerified: true,
    createdAt: getRandomDate(150),
  },
  {
    id: 'ben_003',
    customerId: 'cust_002',
    name: 'Priya Sharma',
    accountNumber: '1234567890123456',
    bankName: 'ICICI Bank',
    ifscCode: 'ICIC0001234',
    nickname: 'Priya',
    isVerified: true,
    createdAt: getRandomDate(180),
  },
  {
    id: 'ben_004',
    customerId: 'cust_004',
    name: 'David Wilson',
    accountNumber: '7890123456789012',
    bankName: 'Axis Bank',
    ifscCode: 'UTIB0001234',
    nickname: 'David',
    isVerified: false,
    createdAt: getRandomDate(100),
  },
  {
    id: 'ben_005',
    customerId: 'cust_005',
    name: 'Amit Patel',
    accountNumber: '3456789012345678',
    bankName: 'Punjab National Bank',
    ifscCode: 'PUNB0001234',
    nickname: 'Amit',
    isVerified: true,
    createdAt: getRandomDate(120),
  },
  {
    id: 'ben_006',
    customerId: 'cust_006',
    name: 'Anita Gupta',
    accountNumber: '5678901234567890',
    bankName: 'Canara Bank',
    ifscCode: 'CNRB0001234',
    nickname: 'Anita',
    isVerified: true,
    createdAt: getRandomDate(80),
  },
  {
    id: 'ben_007',
    customerId: 'cust_007',
    name: 'Ravi Singh',
    accountNumber: '8901234567890123',
    bankName: 'Bank of Baroda',
    ifscCode: 'BARB0001234',
    nickname: 'Ravi',
    isVerified: true,
    createdAt: getRandomDate(60),
  }
];

// Mock Loans
export const mockLoans: Loan[] = [
  {
    id: 'loan_001',
    customerId: 'cust_001',
    loanType: LoanType.HOME,
    principal: 2500000.00,
    interestRate: 8.5,
    tenure: 240,
    emi: 23456.78,
    status: LoanStatus.ACTIVE,
    appliedAt: getRandomDate(400),
    approvedAt: getRandomDate(380),
    disbursedAt: getRandomDate(375),
    nextEmiDate: addDays(new Date(), 15),
    outstandingAmount: 1875000.00,
  },
  {
    id: 'loan_002',
    customerId: 'cust_002',
    loanType: LoanType.PERSONAL,
    principal: 500000.00,
    interestRate: 12.0,
    tenure: 60,
    emi: 11122.22,
    status: LoanStatus.ACTIVE,
    appliedAt: getRandomDate(200),
    approvedAt: getRandomDate(190),
    disbursedAt: getRandomDate(185),
    nextEmiDate: addDays(new Date(), 5),
    outstandingAmount: 345000.00,
  },
  {
    id: 'loan_003',
    customerId: 'cust_004',
    loanType: LoanType.VEHICLE,
    principal: 800000.00,
    interestRate: 9.5,
    tenure: 84,
    emi: 12456.89,
    status: LoanStatus.PENDING,
    appliedAt: getRandomDate(30),
    approvedAt: null,
    disbursedAt: null,
    nextEmiDate: null,
    outstandingAmount: 800000.00,
  },
  {
    id: 'loan_004',
    customerId: 'cust_005',
    loanType: LoanType.EDUCATION,
    principal: 1200000.00,
    interestRate: 7.5,
    tenure: 120,
    emi: 14567.90,
    status: LoanStatus.APPROVED,
    appliedAt: getRandomDate(60),
    approvedAt: getRandomDate(45),
    disbursedAt: null,
    nextEmiDate: null,
    outstandingAmount: 1200000.00,
  },
  {
    id: 'loan_005',
    customerId: 'cust_006',
    loanType: LoanType.BUSINESS,
    principal: 3000000.00,
    interestRate: 11.0,
    tenure: 180,
    emi: 32456.78,
    status: LoanStatus.ACTIVE,
    appliedAt: getRandomDate(300),
    approvedAt: getRandomDate(280),
    disbursedAt: getRandomDate(275),
    nextEmiDate: addDays(new Date(), 20),
    outstandingAmount: 2100000.00,
  },
  {
    id: 'loan_006',
    customerId: 'cust_007',
    loanType: LoanType.PERSONAL,
    principal: 200000.00,
    interestRate: 13.5,
    tenure: 36,
    emi: 6890.12,
    status: LoanStatus.CLOSED,
    appliedAt: getRandomDate(400),
    approvedAt: getRandomDate(385),
    disbursedAt: getRandomDate(380),
    nextEmiDate: null,
    outstandingAmount: 0.00,
  }
];

// Mock Notifications
export const mockNotifications: Notification[] = [
  {
    id: 'notif_001',
    userId: 'usr_001',
    type: NotificationType.TRANSACTION,
    title: 'Transaction Alert',
    message: 'Your account has been debited with ₹2,500 via ATM withdrawal.',
    isRead: false,
    createdAt: getRandomDate(1),
    actionUrl: '/transactions/txn_002',
  },
  {
    id: 'notif_002',
    userId: 'usr_001',
    type: NotificationType.SECURITY,
    title: 'Login Alert',
    message: 'New login detected from Mumbai, Maharashtra at 10:30 AM.',
    isRead: true,
    createdAt: getRandomDate(2),
  },
  {
    id: 'notif_003',
    userId: 'usr_002',
    type: NotificationType.PROMOTIONAL,
    title: 'Special Offer',
    message: 'Get 0% interest on balance transfers for the first 6 months!',
    isRead: false,
    createdAt: getRandomDate(3),
    actionUrl: '/offers/balance-transfer',
  },
  {
    id: 'notif_004',
    userId: 'usr_004',
    type: NotificationType.SYSTEM,
    title: 'System Maintenance',
    message: 'Scheduled maintenance on Sunday 2:00 AM - 4:00 AM. Services may be unavailable.',
    isRead: true,
    createdAt: getRandomDate(5),
  },
  {
    id: 'notif_005',
    userId: 'usr_005',
    type: NotificationType.TRANSACTION,
    title: 'Salary Credited',
    message: 'Your salary of ₹45,000 has been credited to your account.',
    isRead: false,
    createdAt: getRandomDate(2),
    actionUrl: '/transactions/txn_005',
  },
  {
    id: 'notif_006',
    userId: 'usr_008',
    type: NotificationType.SECURITY,
    title: 'Card Blocked',
    message: 'Your debit card ending in 1234 has been blocked due to suspicious activity.',
    isRead: false,
    createdAt: getRandomDate(1),
    actionUrl: '/cards/card_003',
  },
  {
    id: 'notif_007',
    userId: 'usr_007',
    type: NotificationType.PROMOTIONAL,
    title: 'Cashback Offer',
    message: 'Earn 5% cashback on all online transactions this month!',
    isRead: true,
    createdAt: getRandomDate(7),
  },
  {
    id: 'notif_008',
    userId: 'usr_010',
    type: NotificationType.TRANSACTION,
    title: 'Fund Transfer',
    message: 'You have successfully transferred ₹5,000 to Priya Sharma.',
    isRead: false,
    createdAt: getRandomDate(3),
    actionUrl: '/transactions/txn_003',
  }
];

// Helper functions for accessing mock data
export const getMockUserById = (id: string): User | undefined => {
  return mockUsers.find(user => user.id === id);
};

export const getMockCustomerByUserId = (userId: string): Customer | undefined => {
  return mockCustomers.find(customer => customer.userId === userId);
};

export const getMockAccountsByCustomerId = (customerId: string): Account[] => {
  return mockAccounts.filter(account => account.customerId === customerId);
};

export const getMockTransactionsByAccountId = (accountId: string): Transaction[] => {
  return mockTransactions.filter(transaction => transaction.accountId === accountId);
};

export const getMockCardsByAccountId = (accountId: string): Card[] => {
  return mockCards.filter(card => card.accountId === accountId);
};

export const getMockBeneficiariesByCustomerId = (customerId: string): Beneficiary[] => {
  return mockBeneficiaries.filter(beneficiary => beneficiary.customerId === customerId);
};

export const getMockLoansByCustomerId = (customerId: string): Loan[] => {
  return mockLoans.filter(loan => loan.customerId === customerId);
};

export const getMockNotificationsByUserId = (userId: string): Notification[] => {
  return mockNotifications.filter(notification => notification.userId === userId);
};

// Statistics helpers
export const getMockDashboardStats = (customerId: string) => {
  const accounts = getMockAccountsByCustomerId(customerId);
  const totalBalance = accounts.reduce((sum, account) => sum + account.balance, 0);
  const activeLoans = getMockLoansByCustomerId(customerId).filter(loan => loan.status === LoanStatus.ACTIVE);
  const totalLoanAmount = activeLoans.reduce((sum, loan) => sum + loan.outstandingAmount, 0);
  
  const recentTransactions = accounts.flatMap(account => 
    getMockTransactionsByAccountId(account.id)
  ).sort((a, b) => b.createdAt.getTime() - a.createdAt.getTime()).slice(0, 5);

  return {
    totalBalance,
    accountsCount: accounts.length,
    activeLoansCount: activeLoans.length,
    totalLoanAmount,
    recentTransactions,
  };
};

export default {
  mockUsers,
  mockCustomers,
  mockAccounts,
  mockTransactions,
  mockCards,
  mockBeneficiaries,
  mockLoans,
  mockNotifications,
  getMockUserById,
  getMockCustomerByUserId,
  getMockAccountsByCustomerId,
  getMockTransactionsByAccountId,
  getMockCardsByAccountId,
  getMockBeneficiariesByCustomerId,
  getMockLoansByCustomerId,
  getMockNotificationsByUserId,
  getMockDashboardStats,
};