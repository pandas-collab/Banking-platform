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
  LOAN = 'Loan'
}

// Transaction types enum
export enum TransactionType {
  CREDIT = 'Credit',
  DEBIT = 'Debit',
  TRANSFER = 'Transfer',
  PAYMENT = 'Payment'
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
  CREDIT = 'Credit'
}

// Card status enum
export enum CardStatus {
  ACTIVE = 'Active',
  BLOCKED = 'Blocked',
  EXPIRED = 'Expired'
}

// Loan types enum
export enum LoanType {
  PERSONAL = 'Personal',
  HOME = 'Home',
  CAR = 'Car',
  BUSINESS = 'Business'
}

// Loan status enum
export enum LoanStatus {
  PENDING = 'Pending',
  APPROVED = 'Approved',
  ACTIVE = 'Active',
  CLOSED = 'Closed',
  REJECTED = 'Rejected'
}

// Notification status enum
export enum NotificationStatus {
  UNREAD = 'Unread',
  READ = 'Read'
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
  lastLogin: Date;
  createdAt: Date;
  avatar?: string;
}

export interface Customer {
  id: string;
  userId: string;
  dateOfBirth: Date;
  address: string;
  city: string;
  state: string;
  pincode: string;
  panNumber: string;
  aadharNumber: string;
  kycStatus: string;
  customerSince: Date;
  creditScore: number;
}

export interface Account {
  id: string;
  customerId: string;
  accountNumber: string;
  accountType: AccountType;
  balance: number;
  currency: string;
  isActive: boolean;
  createdAt: Date;
  interestRate?: number;
  minimumBalance: number;
}

export interface Transaction {
  id: string;
  accountId: string;
  type: TransactionType;
  amount: number;
  currency: string;
  description: string;
  status: TransactionStatus;
  createdAt: Date;
  completedAt?: Date;
  referenceNumber: string;
  fromAccount?: string;
  toAccount?: string;
  category: string;
}

export interface Card {
  id: string;
  accountId: string;
  cardNumber: string;
  cardType: CardType;
  expiryDate: Date;
  cvv: string;
  status: CardStatus;
  cardHolderName: string;
  issueDate: Date;
  creditLimit?: number;
  availableCredit?: number;
}

export interface Loan {
  id: string;
  customerId: string;
  loanType: LoanType;
  principal: number;
  interestRate: number;
  tenure: number;
  emi: number;
  outstandingAmount: number;
  status: LoanStatus;
  applicationDate: Date;
  approvalDate?: Date;
  disbursalDate?: Date;
  nextEmiDate?: Date;
}

export interface Beneficiary {
  id: string;
  customerId: string;
  name: string;
  accountNumber: string;
  ifscCode: string;
  bankName: string;
  nickname?: string;
  isVerified: boolean;
  addedAt: Date;
}

export interface Notification {
  id: string;
  userId: string;
  title: string;
  message: string;
  status: NotificationStatus;
  createdAt: Date;
  readAt?: Date;
  type: string;
  priority: 'Low' | 'Medium' | 'High';
}

// Mock data arrays
export const mockUsers: User[] = [
  {
    id: 'usr_001',
    email: 'priya.sharma@email.com',
    firstName: 'Priya',
    lastName: 'Sharma',
    role: UserRole.CUSTOMER,
    phone: '+91-9876543210',
    isVerified: true,
    lastLogin: new Date('2024-01-15T10:30:00Z'),
    createdAt: new Date('2023-06-15T08:00:00Z'),
    avatar: '/avatars/priya.jpg'
  },
  {
    id: 'usr_002',
    email: 'rajesh.kumar@email.com',
    firstName: 'Rajesh',
    lastName: 'Kumar',
    role: UserRole.CUSTOMER,
    phone: '+91-8765432109',
    isVerified: true,
    lastLogin: new Date('2024-01-14T16:45:00Z'),
    createdAt: new Date('2023-03-20T09:15:00Z'),
    avatar: '/avatars/rajesh.jpg'
  },
  {
    id: 'usr_003',
    email: 'sarah.johnson@email.com',
    firstName: 'Sarah',
    lastName: 'Johnson',
    role: UserRole.CUSTOMER,
    phone: '+91-7654321098',
    isVerified: false,
    lastLogin: new Date('2024-01-13T14:20:00Z'),
    createdAt: new Date('2024-01-10T11:30:00Z')
  },
  {
    id: 'usr_004',
    email: 'amit.patel@email.com',
    firstName: 'Amit',
    lastName: 'Patel',
    role: UserRole.EMPLOYEE,
    phone: '+91-6543210987',
    isVerified: true,
    lastLogin: new Date('2024-01-15T09:00:00Z'),
    createdAt: new Date('2022-08-10T10:00:00Z')
  },
  {
    id: 'usr_005',
    email: 'neha.gupta@email.com',
    firstName: 'Neha',
    lastName: 'Gupta',
    role: UserRole.MANAGER,
    phone: '+91-5432109876',
    isVerified: true,
    lastLogin: new Date('2024-01-15T08:15:00Z'),
    createdAt: new Date('2021-12-05T12:00:00Z')
  },
  {
    id: 'usr_006',
    email: 'vikram.singh@email.com',
    firstName: 'Vikram',
    lastName: 'Singh',
    role: UserRole.CUSTOMER,
    phone: '+91-4321098765',
    isVerified: true,
    lastLogin: new Date('2024-01-12T18:30:00Z'),
    createdAt: new Date('2023-09-18T15:45:00Z')
  },
  {
    id: 'usr_007',
    email: 'anita.verma@email.com',
    firstName: 'Anita',
    lastName: 'Verma',
    role: UserRole.CUSTOMER,
    phone: '+91-3210987654',
    isVerified: true,
    lastLogin: new Date('2024-01-11T12:15:00Z'),
    createdAt: new Date('2023-11-22T09:30:00Z')
  },
  {
    id: 'usr_008',
    email: 'rohit.sharma@email.com',
    firstName: 'Rohit',
    lastName: 'Sharma',
    role: UserRole.ADMIN,
    phone: '+91-2109876543',
    isVerified: true,
    lastLogin: new Date('2024-01-15T07:45:00Z'),
    createdAt: new Date('2020-01-15T10:00:00Z')
  },
  {
    id: 'usr_009',
    email: 'kavita.joshi@email.com',
    firstName: 'Kavita',
    lastName: 'Joshi',
    role: UserRole.CUSTOMER,
    phone: '+91-1098765432',
    isVerified: true,
    lastLogin: new Date('2024-01-10T20:00:00Z'),
    createdAt: new Date('2023-07-08T13:20:00Z')
  },
  {
    id: 'usr_010',
    email: 'suresh.reddy@email.com',
    firstName: 'Suresh',
    lastName: 'Reddy',
    role: UserRole.CUSTOMER,
    phone: '+91-0987654321',
    isVerified: false,
    lastLogin: new Date('2024-01-09T11:10:00Z'),
    createdAt: new Date('2024-01-05T16:30:00Z')
  }
];

export const mockCustomers: Customer[] = [
  {
    id: 'cust_001',
    userId: 'usr_001',
    dateOfBirth: new Date('1988-05-15'),
    address: '123 MG Road, Sector 15',
    city: 'Mumbai',
    state: 'Maharashtra',
    pincode: '400001',
    panNumber: 'ABCDE1234F',
    aadharNumber: '1234-5678-9012',
    kycStatus: 'Verified',
    customerSince: new Date('2023-06-15'),
    creditScore: 750
  },
  {
    id: 'cust_002',
    userId: 'usr_002',
    dateOfBirth: new Date('1985-03-20'),
    address: '456 Park Street, Block A',
    city: 'Delhi',
    state: 'Delhi',
    pincode: '110001',
    panNumber: 'FGHIJ5678K',
    aadharNumber: '2345-6789-0123',
    kycStatus: 'Verified',
    customerSince: new Date('2023-03-20'),
    creditScore: 720
  },
  {
    id: 'cust_003',
    userId: 'usr_003',
    dateOfBirth: new Date('1992-08-10'),
    address: '789 Brigade Road',
    city: 'Bangalore',
    state: 'Karnataka',
    pincode: '560001',
    panNumber: 'KLMNO9012P',
    aadharNumber: '3456-7890-1234',
    kycStatus: 'Pending',
    customerSince: new Date('2024-01-10'),
    creditScore: 680
  },
  {
    id: 'cust_004',
    userId: 'usr_006',
    dateOfBirth: new Date('1990-12-05'),
    address: '321 Commercial Street',
    city: 'Chennai',
    state: 'Tamil Nadu',
    pincode: '600001',
    panNumber: 'PQRST3456U',
    aadharNumber: '4567-8901-2345',
    kycStatus: 'Verified',
    customerSince: new Date('2023-09-18'),
    creditScore: 780
  },
  {
    id: 'cust_005',
    userId: 'usr_007',
    dateOfBirth: new Date('1987-09-25'),
    address: '654 Residency Road',
    city: 'Pune',
    state: 'Maharashtra',
    pincode: '411001',
    panNumber: 'UVWXY7890Z',
    aadharNumber: '5678-9012-3456',
    kycStatus: 'Verified',
    customerSince: new Date('2023-11-22'),
    creditScore: 695
  },
  {
    id: 'cust_006',
    userId: 'usr_009',
    dateOfBirth: new Date('1983-11-18'),
    address: '987 Main Market',
    city: 'Hyderabad',
    state: 'Telangana',
    pincode: '500001',
    panNumber: 'ABCXY1357B',
    aadharNumber: '6789-0123-4567',
    kycStatus: 'Verified',
    customerSince: new Date('2023-07-08'),
    creditScore: 740
  },
  {
    id: 'cust_007',
    userId: 'usr_010',
    dateOfBirth: new Date('1995-02-14'),
    address: '147 City Center',
    city: 'Kolkata',
    state: 'West Bengal',
    pincode: '700001',
    panNumber: 'DEFGH2468C',
    aadharNumber: '7890-1234-5678',
    kycStatus: 'Pending',
    customerSince: new Date('2024-01-05'),
    creditScore: 650
  }
];

export const mockAccounts: Account[] = [
  {
    id: 'acc_001',
    customerId: 'cust_001',
    accountNumber: '1234567890',
    accountType: AccountType.SAVINGS,
    balance: 125000.50,
    currency: 'INR',
    isActive: true,
    createdAt: new Date('2023-06-15'),
    interestRate: 3.5,
    minimumBalance: 10000
  },
  {
    id: 'acc_002',
    customerId: 'cust_002',
    accountNumber: '2345678901',
    accountType: AccountType.CURRENT,
    balance: 450000.75,
    currency: 'INR',
    isActive: true,
    createdAt: new Date('2023-03-20'),
    minimumBalance: 25000
  },
  {
    id: 'acc_003',
    customerId: 'cust_003',
    accountNumber: '3456789012',
    accountType: AccountType.SAVINGS,
    balance: 85000.25,
    currency: 'INR',
    isActive: true,
    createdAt: new Date('2024-01-10'),
    interestRate: 3.5,
    minimumBalance: 10000
  },
  {
    id: 'acc_004',
    customerId: 'cust_004',
    accountNumber: '4567890123',
    accountType: AccountType.FIXED_DEPOSIT,
    balance: 500000.00,
    currency: 'INR',
    isActive: true,
    createdAt: new Date('2023-09-18'),
    interestRate: 6.5,
    minimumBalance: 0
  },
  {
    id: 'acc_005',
    customerId: 'cust_005',
    accountNumber: '5678901234',
    accountType: AccountType.SAVINGS,
    balance: 275000.80,
    currency: 'INR',
    isActive: true,
    createdAt: new Date('2023-11-22'),
    interestRate: 3.5,
    minimumBalance: 10000
  },
  {
    id: 'acc_006',
    customerId: 'cust_006',
    accountNumber: '6789012345',
    accountType: AccountType.CURRENT,
    balance: 750000.00,
    currency: 'INR',
    isActive: true,
    createdAt: new Date('2023-07-08'),
    minimumBalance: 25000
  },
  {
    id: 'acc_007',
    customerId: 'cust_007',
    accountNumber: '7890123456',
    accountType: AccountType.SAVINGS,
    balance: 52000.15,
    currency: 'INR',
    isActive: true,
    createdAt: new Date('2024-01-05'),
    interestRate: 3.5,
    minimumBalance: 10000
  }
];

export const mockTransactions: Transaction[] = [
  {
    id: 'txn_001',
    accountId: 'acc_001',
    type: TransactionType.CREDIT,
    amount: 25000.00,
    currency: 'INR',
    description: 'Salary Credit',
    status: TransactionStatus.COMPLETED,
    createdAt: new Date('2024-01-15T09:30:00Z'),
    completedAt: new Date('2024-01-15T09:30:00Z'),
    referenceNumber: 'REF001234567',
    category: 'Income'
  },
  {
    id: 'txn_002',
    accountId: 'acc_001',
    type: TransactionType.DEBIT,
    amount: 5000.00,
    currency: 'INR',
    description: 'ATM Withdrawal',
    status: TransactionStatus.COMPLETED,
    createdAt: new Date('2024-01-14T14:20:00Z'),
    completedAt: new Date('2024-01-14T14:20:00Z'),
    referenceNumber: 'REF001234568',
    category: 'Cash Withdrawal'
  },
  {
    id: 'txn_003',
    accountId: 'acc_002',
    type: TransactionType.TRANSFER,
    amount: 15000.00,
    currency: 'INR',
    description: 'Fund Transfer to Priya Sharma',
    status: TransactionStatus.COMPLETED,
    createdAt: new Date('2024-01-13T16:45:00Z'),
    completedAt: new Date('2024-01-13T16:45:00Z'),
    referenceNumber: 'REF001234569',
    fromAccount: '2345678901',
    toAccount: '1234567890',
    category: 'Transfer'
  },
  {
    id: 'txn_004',
    accountId: 'acc_003',
    type: TransactionType.PAYMENT,
    amount: 2500.00,
    currency: 'INR',
    description: 'Online Shopping - Amazon',
    status: TransactionStatus.COMPLETED,
    createdAt: new Date('2024-01-12T11:15:00Z'),
    completedAt: new Date('2024-01-12T11:15:00Z'),
    referenceNumber: 'REF001234570',
    category: 'Shopping'
  },
  {
    id: 'txn_005',
    accountId: 'acc_004',
    type: TransactionType.CREDIT,
    amount: 500000.00,
    currency: 'INR',
    description: 'Fixed Deposit Investment',
    status: TransactionStatus.COMPLETED,
    createdAt: new Date('2024-01-10T10:00:00Z'),
    completedAt: new Date('2024-01-10T10:00:00Z'),
    referenceNumber: 'REF001234571',
    category: 'Investment'
  },
  {
    id: 'txn_006',
    accountId: 'acc_005',
    type: TransactionType.DEBIT,
    amount: 8000.00,
    currency: 'INR',
    description: 'Electricity Bill Payment',
    status: TransactionStatus.COMPLETED,
    createdAt: new Date('2024-01-09T18:30:00Z'),
    completedAt: new Date('2024-01-09T18:30:00Z'),
    referenceNumber: 'REF001234572',
    category: 'Utilities'
  },
  {
    id: 'txn_007',
    accountId: 'acc_001',
    type: TransactionType.DEBIT,
    amount: 1200.00,
    currency: 'INR',
    description: 'Mobile Recharge',
    status: TransactionStatus.PENDING,
    createdAt: new Date('2024-01-15T19:45:00Z'),
    referenceNumber: 'REF001234573',
    category: 'Telecom'
  },
  {
    id: 'txn_008',
    accountId: 'acc_006',
    type: TransactionType.CREDIT,
    amount: 75000.00,
    currency: 'INR',
    description: 'Business Revenue',
    status: TransactionStatus.COMPLETED,
    createdAt: new Date('2024-01-08T12:00:00Z'),
    completedAt: new Date('2024-01-08T12:00:00Z'),
    referenceNumber: 'REF001234574',
    category: 'Business'
  }
];

export const mockCards: Card[] = [
  {
    id: 'card_001',
    accountId: 'acc_001',
    cardNumber: '4532-1234-5678-9012',
    cardType: CardType.DEBIT,
    expiryDate: new Date('2027-06-30'),
    cvv: '123',
    status: CardStatus.ACTIVE,
    cardHolderName: 'PRIYA SHARMA',
    issueDate: new Date('2023-06-15')
  },
  {
    id: 'card_002',
    accountId: 'acc_002',
    cardNumber: '5432-2345-6789-0123',
    cardType: CardType.CREDIT,
    expiryDate: new Date('2026-12-31'),
    cvv: '456',
    status: CardStatus.ACTIVE,
    cardHolderName: 'RAJESH KUMAR',
    issueDate: new Date('2023-03-20'),
    creditLimit: 200000,
    availableCredit: 185000
  },
  {
    id: 'card_003',
    accountId: 'acc_003',
    cardNumber: '4111-3456-7890-1234',
    cardType: CardType.DEBIT,
    expiryDate: new Date('2028-01-31'),
    cvv: '789',
    status: CardStatus.ACTIVE,
    cardHolderName: 'SARAH JOHNSON',
    issueDate: new Date('2024-01-10')
  },
  {
    id: 'card_004',
    accountId: 'acc_005',
    cardNumber: '4567-4567-8901-2345',
    cardType: CardType.DEBIT,
    expiryDate: new Date('2027-11-30'),
    cvv: '012',
    status: CardStatus.BLOCKED,
    cardHolderName: 'ANITA VERMA',
    issueDate: new Date('2023-11-22')
  },
  {
    id: 'card_005',
    accountId: 'acc_006',
    cardNumber: '5555-5678-9012-3456',
    cardType: CardType.CREDIT,
    expiryDate: new Date('2026-07-31'),
    cvv: '345',
    status: CardStatus.ACTIVE,
    cardHolderName: 'KAVITA JOSHI',
    issueDate: new Date('2023-07-08'),
    creditLimit: 300000,
    availableCredit: 275000
  }
];

export const mockLoans: Loan[] = [
  {
    id: 'loan_001',
    customerId: 'cust_002',
    loanType: LoanType.HOME,
    principal: 2500000,
    interestRate: 8.5,
    tenure: 240, // months
    emi: 21321.50,
    outstandingAmount: 2350000,
    status: LoanStatus.ACTIVE,
    applicationDate: new Date('2023-02-15'),
    approvalDate: new Date('2023-03-01'),
    disbursalDate: new Date('2023-03-15'),
    nextEmiDate: new Date('2024-02-01')
  },
  {
    id: 'loan_002',
    customerId: 'cust_004',
    loanType: LoanType.CAR,
    principal: 800000,
    interestRate: 9.5,
    tenure: 60, // months
    emi: 16789.25,
    outstandingAmount: 650000,
    status: LoanStatus.ACTIVE,
    applicationDate: new Date('2023-08-10'),
    approvalDate: new Date('2023-08-20'),
    disbursalDate: new Date('2023-09-01'),
    nextEmiDate: new Date('2024-02-01')
  },
  {
    id: 'loan_003',
    customerId: 'cust_001',
    loanType: LoanType.PERSONAL,
    principal: 300000,
    interestRate: 12.5,
    tenure: 36, // months
    emi: 10034.75,
    outstandingAmount: 180000,
    status: LoanStatus.ACTIVE,
    applicationDate: new Date('2023-10-05'),
    approvalDate: new Date('2023-10-15'),
    disbursalDate: new Date('2023-10-20'),
    nextEmiDate: new Date('2024-02-01')
  },
  {
    id: 'loan_004',
    customerId: 'cust_006',
    loanType: LoanType.BUSINESS,
    principal: 1500000,
    interestRate: 11.0,
    tenure: 84, // months
    emi: 22145.80,
    outstandingAmount: 1350000,
    status: LoanStatus.ACTIVE,
    applicationDate: new Date('2023-06-20'),
    approvalDate: new Date('2023-07-01'),
    disbursalDate: new Date('2023-07-15'),
    nextEmiDate: new Date('2024-02-01')
  },
  {
    id: 'loan_005',
    customerId: 'cust_007',
    loanType: LoanType.PERSONAL,
    principal: 150000,
    interestRate: 13.5,
    tenure: 24, // months
    emi: 7234.50,
    outstandingAmount: 150000,
    status: LoanStatus.PENDING,
    applicationDate: new Date('2024-01-05')
  }
];

export const mockBeneficiaries: Beneficiary[] = [
  {
    id: 'ben_001',
    customerId: 'cust_001',
    name: 'Rajesh Kumar',
    accountNumber: '2345678901',
    ifscCode: 'ICIC0001234',
    bankName: 'ICICI Bank',
    nickname: 'Rajesh Bhai',
    isVerified: true,
    addedAt: new Date('2023-07-15')
  },
  {
    id: 'ben_002',
    customerId: 'cust_001',
    name: 'Anita Sharma',
    accountNumber: '9876543210',
    ifscCode: 'HDFC0002345',
    bankName: 'HDFC Bank',
    nickname: 'Mom',
    isVerified: true,
    addedAt: new Date('2023-08-20')
  },
  {
    id: 'ben_003',
    customerId: 'cust_002',
    name: 'Priya Sharma',
    accountNumber: '1234567890',
    ifscCode: 'SBIN0001234',
    bankName: 'State Bank of India',
    isVerified: true,
    addedAt: new Date('2023-04-10')
  },
  {
    id: 'ben_004',
    customerId: 'cust_002',
    name: 'Vikram Singh',
    accountNumber: '4567890123',
    ifscCode: 'AXIS0003456',
    bankName: 'Axis Bank',
    nickname: 'Office Partner',
    isVerified: true,
    addedAt: new Date('2023-09-05')
  },
  {
    id: 'ben_005',
    customerId: 'cust_004',
    name: 'Neha Patel',
    accountNumber: '3456789012',
    ifscCode: 'KOTAK000456',
    bankName: 'Kotak Mahindra Bank',
    nickname: 'Sister',
    isVerified: false,
    addedAt: new Date('2024-01-08')
  },
  {
    id: 'ben_006',
    customerId: 'cust_005',
    name: 'Rohit Verma',
    accountNumber: '8765432109',
    ifscCode: 'PUNB0004567',
    bankName: 'Punjab National Bank',
    isVerified: true,
    addedAt: new Date('2023-12-15')
  }
];

export const mockNotifications: Notification[] = [
  {
    id: 'notif_001',
    userId: 'usr_001',
    title: 'Transaction Alert',
    message: 'Your account has been debited with Rs. 5,000 via ATM withdrawal.',
    status: NotificationStatus.READ,
    createdAt: new Date('2024-01-14T14:20:00Z'),
    readAt: new Date('2024-01-14T15:30:00Z'),
    type: 'Transaction',
    priority: 'High'
  },
  {
    id: 'notif_002',
    userId: 'usr_001',
    title: 'Salary Credited',
    message: 'Your salary of Rs. 25,000 has been credited to your account.',
    status: NotificationStatus.READ,
    createdAt: new Date('2024-01-15T09:30:00Z'),
    readAt: new Date('2024-01-15T10:00:00Z'),
    type: 'Transaction',
    priority: 'Medium'
  },
  {
    id: 'notif_003',
    userId: 'usr_002',
    title: 'EMI Reminder',
    message: 'Your home loan EMI of Rs. 21,321.50 is due on 1st Feb 2024.',
    status: NotificationStatus.UNREAD,
    createdAt: new Date('2024-01-15T08:00:00Z'),
    type: 'Reminder',
    priority: 'High'
  },
  {
    id: 'notif_004',
    userId: 'usr_003',
    title: 'KYC Pending',
    message: 'Please complete your KYC verification to enjoy all banking services.',
    status: NotificationStatus.UNREAD,
    createdAt: new Date('2024-01-13T10:00:00Z'),
    type: 'KYC',
    priority: 'Medium'
  },
  {
    id: 'notif_005',
    userId: 'usr_001',
    title: 'Card Payment Alert',
    message: 'Your debit card was used for Rs. 2,500 at Amazon.',
    status: NotificationStatus.UNREAD,
    createdAt: new Date('2024-01-12T11:15:00Z'),
    type: 'Transaction',
    priority: 'High'
  },
  {
    id: 'notif_006',
    userId: 'usr_004',
    title: 'Fixed Deposit Maturity',
    message: 'Your FD of Rs. 5,00,000 will mature on 15th March 2024.',
    status: NotificationStatus.READ,
    createdAt: new Date('2024-01-10T12:00:00Z'),
    readAt: new Date('2024-01-10T14:30:00Z'),
    type: 'Investment',
    priority: 'Medium'
  },
  {
    id: 'notif_007',
    userId: 'usr_006',
    title: 'Low Balance Alert',
    message: 'Your account balance is below minimum balance requirement.',
    status: NotificationStatus.UNREAD,
    createdAt: new Date('2024-01-09T16:45:00Z'),
    type: 'Alert',
    priority: 'High'
  },
  {
    id: 'notif_008',
    userId: 'usr_009',
    title: 'Welcome to Digital Banking',
    message: 'Congratulations! Your account has been successfully created.',
    status: NotificationStatus.READ,
    createdAt: new Date('2023-07-08T13:20:00Z'),
    readAt: new Date('2023-07-08T14:00:00Z'),
    type: 'Welcome',
    priority: 'Low'
  }
];

// Helper functions to filter and retrieve data
export const getUsersByRole = (role: UserRole): User[] => {
  return mockUsers.filter(user => user.role === role);
};

export const getCustomerAccounts = (customerId: string): Account[] => {
  return mockAccounts.filter(account => account.customerId === customerId);
};

export const getAccountTransactions = (accountId: string): Transaction[] => {
  return mockTransactions.filter(transaction => transaction.accountId === accountId);
};

export const getUserNotifications = (userId: string): Notification[] => {
  return mockNotifications.filter(notification => notification.userId === userId);
};

export const getCustomerLoans = (customerId: string): Loan[] => {
  return mockLoans.filter(loan => loan.customerId === customerId);
};

export const getCustomerBeneficiaries = (customerId: string): Beneficiary[] => {
  return mockBeneficiaries.filter(beneficiary => beneficiary.customerId === customerId);
};

export const getAccountCards = (accountId: string): Card[] => {
  return mockCards.filter(card => card.accountId === accountId);
};

// Utility function to generate random transaction reference numbers
export const generateReferenceNumber = (): string => {
  return 'REF' + Math.random().toString(36).substr(2, 9).toUpperCase();
};

// Utility function to format currency
export const formatCurrency = (amount: number, currency: string = 'INR'): string => {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 2
  }).format(amount);
};

// Utility function to format account number for display
export const formatAccountNumber = (accountNumber: string): string => {
  return `****${accountNumber.slice(-4)}`;
};

// Export all mock data as a single object for convenience
export const mockData = {
  users: mockUsers,
  customers: mockCustomers,
  accounts: mockAccounts,
  transactions: mockTransactions,
  cards: mockCards,
  loans: mockLoans,
  beneficiaries: mockBeneficiaries,
  notifications: mockNotifications
};