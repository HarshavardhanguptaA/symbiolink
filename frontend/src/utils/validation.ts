export const validateNumber = (val: any, allowZero = false): string | null => {
  if (val === '' || val === null || val === undefined) return 'Required';
  const num = Number(val);
  if (isNaN(num) || !isFinite(num)) return 'Invalid number';
  if (!allowZero && num <= 0) return 'Must be greater than 0';
  if (allowZero && num < 0) return 'Cannot be negative';
  return null;
};

export const validateString = (val: string): string | null => {
  if (!val || val.trim().length === 0) return 'Required';
  return null;
};
