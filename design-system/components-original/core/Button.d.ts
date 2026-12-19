export interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'ghost' | 'negative';
  size?: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  children?: React.ReactNode;
  onClick?: () => void;
}
