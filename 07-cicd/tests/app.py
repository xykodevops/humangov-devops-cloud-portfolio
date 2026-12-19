"""Regras de exemplo usadas no estagio de teste do pipeline."""

BONUS_RATES = {1: 0, 2: 0.05, 3: 0.1, 4: 0.15, 5: 0.2}


def home_page(state):
    if not state:
        raise ValueError("State cannot be empty")
    return 'Human Resources Management System - State of ' + state


def calculate_bonus(salary, performance_rating):
    if salary <= 0:
        raise ValueError("Salary must be positive")
    if performance_rating not in BONUS_RATES:
        raise ValueError("Performance rating must be between 1 and 5")
    return salary * BONUS_RATES[performance_rating]
