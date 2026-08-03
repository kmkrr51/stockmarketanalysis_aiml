describe('Login Flow', () => {
  beforeEach(() => {
    cy.visit('http://localhost:5173/login');
  });

  it('should login with valid credentials', () => {
    cy.get('input[placeholder*="you@example.com"]').type('test@example.com');
    cy.get('input[type="password"]').type('password123');
    cy.get('button').contains('Sign in').click();

    cy.url().should('include', '/');
    cy.contains('Dashboard').should('be.visible');
  });

  it('should show error on invalid credentials', () => {
    cy.get('input[placeholder*="you@example.com"]').type('wrong@example.com');
    cy.get('input[type="password"]').type('wrongpassword');
    cy.get('button').contains('Sign in').click();

    cy.contains('Invalid credentials').should('be.visible');
  });
});

describe('Prediction Flow', () => {
  beforeEach(() => {
    cy.login('test@example.com', 'password123');
    cy.visit('http://localhost:5173/predictions');
  });

  it('should run a prediction', () => {
    cy.get('input[placeholder*="e.g., AAPL"]').type('AAPL');
    cy.get('button').contains('Run Prediction').click();

    cy.contains('Running...').should('be.visible');
    cy.contains('Processing', { timeout: 60000 }).should('be.visible');
  });

  it('should display prediction results', () => {
    cy.get('input[placeholder*="e.g., AAPL"]').type('AAPL');
    cy.get('button').contains('Run Prediction').click();

    cy.contains('Completed', { timeout: 60000 }).should('be.visible');
    cy.get('canvas').should('be.visible'); // Chart should render
  });
});

describe('Model Comparison', () => {
  beforeEach(() => {
    cy.login('test@example.com', 'password123');
    cy.visit('http://localhost:5173/models');
  });

  it('should load and compare models', () => {
    cy.get('input[placeholder*="e.g., AAPL"]').type('AAPL');
    cy.contains('MAPE').should('be.visible');
    cy.contains('R²').should('be.visible');
  });
});
