// Frontend validation utilities

export const validateEmail = (email) => {
  if (!email || !email.trim()) {
    return { valid: false, message: 'Email is required' };
  }
  const emailPattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
  if (!emailPattern.test(email)) {
    return { valid: false, message: 'Invalid email format' };
  }
  return { valid: true, message: '' };
};

export const validatePassword = (password) => {
  if (!password) {
    return { valid: false, message: 'Password is required' };
  }
  if (password.length < 8) {
    return { valid: false, message: 'Password must be at least 8 characters long' };
  }
  if (!/[A-Z]/.test(password)) {
    return { valid: false, message: 'Password must contain at least one uppercase letter' };
  }
  if (!/[a-z]/.test(password)) {
    return { valid: false, message: 'Password must contain at least one lowercase letter' };
  }
  if (!/[0-9]/.test(password)) {
    return { valid: false, message: 'Password must contain at least one number' };
  }
  return { valid: true, message: '' };
};

export const validateName = (name) => {
  if (!name || !name.trim()) {
    return { valid: false, message: 'Name is required' };
  }
  if (name.trim().length < 2) {
    return { valid: false, message: 'Name must be at least 2 characters' };
  }
  if (name.trim().length > 80) {
    return { valid: false, message: 'Name must be less than 80 characters' };
  }
  return { valid: true, message: '' };
};

export const validateMobile = (mobile) => {
  if (!mobile) {
    return { valid: true, message: '' }; // Optional field
  }
  const mobileStr = String(mobile).trim();
  if (!/^[6-9]\d{9}$/.test(mobileStr)) {
    return { valid: false, message: 'Invalid mobile number. Must be 10 digits starting with 6-9' };
  }
  return { valid: true, message: '' };
};

export const validateVehicleNumber = (vehicleNumber) => {
  if (!vehicleNumber) {
    return { valid: true, message: '' }; // Optional field
  }
  const vehicleStr = vehicleNumber.trim().toUpperCase();
  if (!/^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$/.test(vehicleStr)) {
    return { valid: false, message: 'Invalid vehicle number format (e.g., MH12AB1234)' };
  }
  return { valid: true, message: '' };
};

export const validateRequired = (value, fieldName = 'This field') => {
  if (!value || (typeof value === 'string' && !value.trim())) {
    return { valid: false, message: `${fieldName} is required` };
  }
  return { valid: true, message: '' };
};

export const validateNumber = (value, fieldName = 'This field', min = null, max = null) => {
  const num = Number(value);
  if (isNaN(num)) {
    return { valid: false, message: `${fieldName} must be a number` };
  }
  if (min !== null && num < min) {
    return { valid: false, message: `${fieldName} must be at least ${min}` };
  }
  if (max !== null && num > max) {
    return { valid: false, message: `${fieldName} must be at most ${max}` };
  }
  return { valid: true, message: '' };
};
