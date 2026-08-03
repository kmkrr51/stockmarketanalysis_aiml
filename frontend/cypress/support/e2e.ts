// Cypress support commands
import axios, { AxiosError } from 'axios';

declare global {
  namespace Cypress {
    interface Chainable {
      login(email: string, password: string): Chainable<void>;
      logout(): Chainable<void>;
      apiRequest<T>(method: string, url: string, data?: any): Chainable<T>;
    }
  }
}

// Login command
Cypress.Commands.add('login', (email: string, password: string) => {
  cy.visit('/login');
  cy.get('input[placeholder*="you@example.com"]').type(email);
  cy.get('input[type="password"]').type(password);
  cy.get('button').contains('Sign in').click();
  cy.url().should('include', '/');
});

// Logout command
Cypress.Commands.add('logout', () => {
  cy.get('button').contains('Logout').click();
  cy.url().should('include', '/login');
});

// API request command
Cypress.Commands.add('apiRequest', (method: string, url: string, data?: any) => {
  const token = localStorage.getItem('token');
  return cy.request({
    method,
    url: `http://localhost:8000/api${url}`,
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: data,
    failOnStatusCode: false,
  });
});

export {};
